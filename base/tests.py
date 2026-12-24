from django.test import Client, TestCase
from django.urls import reverse
from base.models import User, Topic, Room, Message


class StudyBuddyFeatureAndErrorTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user1 = User.objects.create_user(
            username='alice',
            email='alice@example.com',
            password='StrongPassword123!',
            name='Alice',
        )
        self.user2 = User.objects.create_user(
            username='bob',
            email='bob@example.com',
            password='StrongPassword123!',
            name='Bob',
        )
        self.topic = Topic.objects.create(name='Python')
        self.room = Room.objects.create(
            host=self.user1,
            topic=self.topic,
            name='Django Help',
            description='Ask Django questions',
        )
        self.msg = Message.objects.create(
            user=self.user2,
            room=self.room,
            body='Hello world',
        )

    def test_health_endpoint(self):
        res = self.client.get(reverse('health'))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.content, b'ok')

    def test_home_page_and_search(self):
        res = self.client.get(reverse('home'))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'Django Help')

        res_filtered = self.client.get(reverse('home') + '?q=Django')
        self.assertEqual(res_filtered.status_code, 200)
        self.assertContains(res_filtered, 'Django Help')

        res_empty = self.client.get(reverse('home') + '?q=NoSuchRoomXYZ')
        self.assertEqual(res_empty.status_code, 200)
        self.assertEqual(res_empty.context['room_count'], 0)
        self.assertContains(res_empty, 'No study rooms found.')

    def test_login_missing_email_does_not_crash(self):
        res = self.client.post(reverse('login'), {'password': 'x'})
        self.assertEqual(res.status_code, 200)
        msgs = [str(m) for m in res.context['messages']]
        self.assertEqual(len(msgs), 1)

    def test_login_nonexistent_user_single_error(self):
        res = self.client.post(reverse('login'), {'email': 'ghost@example.com', 'password': 'bad'})
        msgs = [str(m) for m in res.context['messages']]
        self.assertEqual(msgs, ['Invalid email or password.'])
        self.assertNotContains(res, "class=\"'messages\"")

    def test_login_success_and_logout(self):
        res = self.client.post(
            reverse('login'),
            {'email': 'ALICE@example.com', 'password': 'StrongPassword123!'},
        )
        self.assertRedirects(res, reverse('home'))
        logout_res = self.client.get(reverse('logout'))
        self.assertRedirects(logout_res, reverse('home'))

    def test_register_invalid_shows_clean_message(self):
        res = self.client.post(reverse('register'), {
            'name': 'Bad',
            'username': 'bad',
            'email': 'not-an-email',
            'password1': '123',
            'password2': '456',
        })
        msgs = [str(m) for m in res.context['messages']]
        self.assertEqual(msgs, ['Please correct the errors below.'])
        self.assertContains(res, 'form__error')

    def test_room_detail_valid_and_404(self):
        res = self.client.get(reverse('room', args=[self.room.id]))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'Hello world')

        res_404 = self.client.get(reverse('room', args=[99999]))
        self.assertEqual(res_404.status_code, 404)

    def test_room_post_unauthenticated_redirects(self):
        res = self.client.post(reverse('room', args=[self.room.id]), {'body': 'Unauth msg'})
        self.assertRedirects(res, reverse('login'))
        self.assertEqual(Message.objects.filter(body='Unauth msg').count(), 0)

    def test_room_post_empty_body_rejected(self):
        self.client.force_login(self.user1)
        res = self.client.post(reverse('room', args=[self.room.id]), {'body': '   '}, follow=True)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(Message.objects.filter(body='').count(), 0)
        self.assertContains(res, 'Message cannot be empty.')

    def test_room_message_delete_permission_ui_and_backend(self):
        # Message author sees delete link
        self.client.force_login(self.user2)
        res = self.client.get(reverse('room', args=[self.room.id]))
        self.assertContains(res, reverse('delete-message', args=[self.msg.id]))

        # Non-author (even room host) gets 403 and no delete link
        self.client.force_login(self.user1)
        res_host = self.client.get(reverse('room', args=[self.room.id]))
        self.assertNotContains(res_host, reverse('delete-message', args=[self.msg.id]))
        res_del = self.client.get(reverse('delete-message', args=[self.msg.id]))
        self.assertEqual(res_del.status_code, 403)

    def test_create_room_validation(self):
        self.client.force_login(self.user1)
        before = Room.objects.count()

        res_no_topic = self.client.post(reverse('create-room'), {'name': 'No Topic', 'description': 'desc'})
        self.assertEqual(res_no_topic.status_code, 200)
        self.assertContains(res_no_topic, 'Topic is required.')
        self.assertEqual(Room.objects.count(), before)

        res_no_name = self.client.post(reverse('create-room'), {'topic': 'Test', 'name': '', 'description': 'desc'})
        self.assertEqual(res_no_name.status_code, 200)
        self.assertEqual(Room.objects.count(), before)

        res_ok = self.client.post(
            reverse('create-room'),
            {'topic': 'Math', 'name': 'Calculus Group', 'description': 'Derivatives'},
        )
        self.assertEqual(res_ok.status_code, 302)
        self.assertEqual(Room.objects.count(), before + 1)

    def test_update_and_delete_room_permissions_and_404(self):
        self.client.force_login(self.user2)
        self.assertEqual(self.client.get(reverse('update-room', args=[self.room.id])).status_code, 403)
        self.assertEqual(self.client.get(reverse('delete-room', args=[self.room.id])).status_code, 403)

        self.client.force_login(self.user1)
        self.assertEqual(self.client.get(reverse('update-room', args=[99999])).status_code, 404)
        self.assertEqual(self.client.get(reverse('delete-room', args=[99999])).status_code, 404)

    def test_profile_and_update_user(self):
        self.assertEqual(self.client.get(reverse('user-profile', args=[99999])).status_code, 404)

        self.client.force_login(self.user2)
        res_other = self.client.get(reverse('user-profile', args=[self.user1.id]))
        self.assertNotContains(res_other, 'Edit Profile')

        self.client.force_login(self.user1)
        res_own = self.client.get(reverse('user-profile', args=[self.user1.id]))
        self.assertContains(res_own, 'Edit Profile')

        res_form = self.client.get(reverse('update-user'))
        self.assertContains(res_form, '>Username<')

    def test_topics_and_activities_pages(self):
        res_topics = self.client.get(reverse('topics'))
        self.assertEqual(res_topics.status_code, 200)
        self.assertContains(res_topics, 'Python')

        res_act = self.client.get(reverse('activities'))
        self.assertEqual(res_act.status_code, 200)
        self.assertNotContains(res_act, 'randomuser.me')

    def test_api_endpoints(self):
        self.assertEqual(self.client.get('/api/').status_code, 200)
        res_rooms = self.client.get('/api/rooms/')
        self.assertEqual(res_rooms.status_code, 200)
        self.assertEqual(len(res_rooms.json()), 1)

        res_room = self.client.get(f'/api/rooms/{self.room.id}/')
        self.assertEqual(res_room.status_code, 200)
        self.assertEqual(res_room.json()['name'], 'Django Help')

        res_404 = self.client.get('/api/rooms/99999/')
        self.assertEqual(res_404.status_code, 404)
