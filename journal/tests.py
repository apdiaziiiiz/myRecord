import datetime
import json
import shutil
import tempfile
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from .models import JournalEntry, JournalImage, Topic, TopicImage


TEMP_MEDIA_ROOT = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=TEMP_MEDIA_ROOT)
class EntryEditAndAutosaveTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEMP_MEDIA_ROOT, ignore_errors=True)

    def setUp(self):
        self.user = User.objects.create_user(
            username='tester',
            email='tester@example.com',
            password='StrongPassword123!'
        )
        self.client.force_login(self.user)
        self.entry_date = datetime.date(2026, 12, 1)
        self.entry = JournalEntry.objects.create(
            user=self.user,
            date=self.entry_date,
            mood='neutral',
            content='<p>Initial reflection</p>'
        )

    def test_edit_page_renders_iso_date_hidden_input(self):
        response = self.client.get(reverse('entry_update', kwargs={'pk': self.entry.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="date" value="2026-12-01"')

    def test_create_page_renders_iso_date_hidden_input(self):
        other_date = '2026-12-02'
        response = self.client.get(reverse('entry_create') + f'?date={other_date}')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, f'name="date" value="{other_date}"')

    def test_edit_entry_applies_changes_and_media_and_redirects(self):
        photo = SimpleUploadedFile('photo.jpg', b'fake-jpg-data', content_type='image/jpeg')
        audio = SimpleUploadedFile('voice.mp3', b'fake-mp3-data', content_type='audio/mpeg')
        video = SimpleUploadedFile('clip.mp4', b'fake-mp4-data', content_type='video/mp4')

        response = self.client.post(
            reverse('entry_update', kwargs={'pk': self.entry.pk}),
            data={
                'date': '2026-12-01',
                'mood': 'happy',
                'content': '<p>Updated reflection content</p>',
                'images': [photo],
                'audio': audio,
                'video': video,
            },
        )
        self.assertRedirects(response, reverse('entry_detail', kwargs={'pk': self.entry.pk}))

        self.entry.refresh_from_db()
        self.assertEqual(self.entry.mood, 'happy')
        self.assertEqual(self.entry.content, '<p>Updated reflection content</p>')
        self.assertEqual(self.entry.images.count(), 1)
        self.assertTrue(bool(self.entry.audio))
        self.assertTrue(bool(self.entry.video))

    def test_entry_autosave_on_edit_json_and_files(self):
        # JSON autosave
        json_resp = self.client.post(
            reverse('entry_autosave'),
            data=json.dumps({
                'date': '2026-12-01',
                'mood': 'excited',
                'content': '<p>Autosaved edit</p>',
            }),
            content_type='application/json',
        )
        self.assertEqual(json_resp.status_code, 200)
        payload = json_resp.json()
        self.assertEqual(payload['status'], 'success')
        self.assertEqual(payload['id'], self.entry.pk)

        # Multipart file autosave
        photo = SimpleUploadedFile('snap.png', b'fake-png-data', content_type='image/png')
        audio = SimpleUploadedFile('note.ogg', b'fake-ogg-data', content_type='audio/ogg')
        file_resp = self.client.post(
            reverse('entry_autosave'),
            data={
                'date': '2026-12-01',
                'mood': 'excited',
                'content': '<p>Autosaved edit with media</p>',
                'images': photo,
                'audio': audio,
            },
        )
        self.assertEqual(file_resp.status_code, 200)
        file_payload = file_resp.json()
        self.assertEqual(file_payload['status'], 'success')
        self.assertEqual(len(file_payload['uploaded_images']), 1)
        self.assertTrue(file_payload['has_audio'])

        self.entry.refresh_from_db()
        self.assertEqual(self.entry.mood, 'excited')
        self.assertEqual(self.entry.content, '<p>Autosaved edit with media</p>')
        self.assertEqual(self.entry.images.count(), 1)
        self.assertTrue(bool(self.entry.audio))


@override_settings(MEDIA_ROOT=TEMP_MEDIA_ROOT)
class TopicMediaTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEMP_MEDIA_ROOT, ignore_errors=True)

    def setUp(self):
        self.user = User.objects.create_user(
            username='topicuser',
            email='topic@example.com',
            password='StrongPassword123!'
        )
        self.client.force_login(self.user)

    def test_create_topic_with_image_audio_video(self):
        img1 = SimpleUploadedFile('one.jpg', b'img1-bytes', content_type='image/jpeg')
        img2 = SimpleUploadedFile('two.png', b'img2-bytes', content_type='image/png')
        audio = SimpleUploadedFile('memo.mp3', b'audio-bytes', content_type='audio/mpeg')
        video = SimpleUploadedFile('demo.mp4', b'video-bytes', content_type='video/mp4')

        response = self.client.post(
            reverse('topic_create'),
            data={
                'title': 'Fitness Goals',
                'content': '<p>Run 5k weekly</p>',
                'images': [img1, img2],
                'audio': audio,
                'video': video,
            },
        )
        topic = Topic.objects.get(user=self.user, title='Fitness Goals')
        self.assertRedirects(response, reverse('topic_detail', kwargs={'pk': topic.pk}))
        self.assertEqual(topic.images.count(), 2)
        self.assertTrue(bool(topic.audio))
        self.assertTrue(bool(topic.video))

        detail_resp = self.client.get(reverse('topic_detail', kwargs={'pk': topic.pk}))
        self.assertEqual(detail_resp.status_code, 200)
        self.assertContains(detail_resp, 'media-link-item')
        self.assertContains(detail_resp, 'Photo Attachment')
        self.assertContains(detail_resp, 'Audio Recording')
        self.assertContains(detail_resp, 'Video Memory')

        list_resp = self.client.get(reverse('topic_list'))
        self.assertEqual(list_resp.status_code, 200)
        self.assertContains(list_resp, 'topic-media-badge')

    def test_topic_edit_and_multipart_autosave(self):
        topic = Topic.objects.create(
            user=self.user,
            title='Initial Topic',
            content='<p>Start</p>'
        )

        # Autosave with media files
        img = SimpleUploadedFile('sketch.png', b'sketch-bytes', content_type='image/png')
        video = SimpleUploadedFile('clip.mp4', b'clip-bytes', content_type='video/mp4')
        autosave_resp = self.client.post(
            reverse('topic_autosave'),
            data={
                'id': topic.pk,
                'title': 'Updated Topic Title',
                'content': '<p>Updated via autosave</p>',
                'images': img,
                'video': video,
            },
        )
        self.assertEqual(autosave_resp.status_code, 200)
        payload = autosave_resp.json()
        self.assertEqual(payload['status'], 'success')
        self.assertEqual(payload['id'], topic.pk)
        self.assertEqual(len(payload['uploaded_images']), 1)
        self.assertTrue(payload['has_video'])

        # Edit form submit
        audio = SimpleUploadedFile('voice.mp3', b'voice-bytes', content_type='audio/mpeg')
        update_resp = self.client.post(
            reverse('topic_update', kwargs={'pk': topic.pk}),
            data={
                'title': 'Final Topic Title',
                'content': '<p>Final content</p>',
                'audio': audio,
            },
        )
        self.assertRedirects(update_resp, reverse('topic_detail', kwargs={'pk': topic.pk}))

        topic.refresh_from_db()
        self.assertEqual(topic.title, 'Final Topic Title')
        self.assertEqual(topic.content, '<p>Final content</p>')
        self.assertEqual(topic.images.count(), 1)
        self.assertTrue(bool(topic.audio))
        self.assertTrue(bool(topic.video))

    def test_topic_autosave_creates_new_topic_with_media(self):
        img = SimpleUploadedFile('new.jpg', b'new-bytes', content_type='image/jpeg')
        resp = self.client.post(
            reverse('topic_autosave'),
            data={
                'title': '',
                'content': '<p><br></p>',
                'images': img,
            },
        )
        self.assertEqual(resp.status_code, 200)
        payload = resp.json()
        self.assertEqual(payload['status'], 'success')
        topic = Topic.objects.get(pk=payload['id'])
        self.assertEqual(topic.title, 'Untitled Topic')
        self.assertEqual(topic.images.count(), 1)


@override_settings(MEDIA_ROOT=TEMP_MEDIA_ROOT)
class MediaRemovalAndCleanEditorTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEMP_MEDIA_ROOT, ignore_errors=True)

    def setUp(self):
        self.user = User.objects.create_user(
            username='mediauser',
            email='mediauser@example.com',
            password='StrongPassword123!'
        )
        self.other_user = User.objects.create_user(
            username='otheruser',
            email='other@example.com',
            password='StrongPassword123!'
        )
        self.client.force_login(self.user)

    def test_new_entry_and_topic_forms_do_not_prefill_none(self):
        entry_resp = self.client.get(reverse('entry_create') + '?date=2026-12-03')
        self.assertEqual(entry_resp.status_code, 200)
        self.assertNotContains(entry_resp, '<div id="editor-container">\n                None')
        self.assertNotContains(entry_resp, '>None<')

        topic_resp = self.client.get(reverse('topic_create'))
        self.assertEqual(topic_resp.status_code, 200)
        self.assertNotContains(topic_resp, '<div id="editor-container">\n                None')
        self.assertNotContains(topic_resp, '>None<')

    def test_entry_remove_individual_image_audio_and_video(self):
        entry = JournalEntry.objects.create(
            user=self.user,
            date=datetime.date(2026, 12, 4),
            mood='happy',
            content='<p>Test</p>',
            audio=SimpleUploadedFile('voice.mp3', b'audio-data', content_type='audio/mpeg'),
            video=SimpleUploadedFile('clip.mp4', b'video-data', content_type='video/mp4'),
        )
        img1 = JournalImage.objects.create(
            entry=entry,
            image=SimpleUploadedFile('one.jpg', b'img1-data', content_type='image/jpeg'),
        )
        img2 = JournalImage.objects.create(
            entry=entry,
            image=SimpleUploadedFile('two.jpg', b'img2-data', content_type='image/jpeg'),
        )

        edit_resp = self.client.get(reverse('entry_update', kwargs={'pk': entry.pk}))
        self.assertEqual(edit_resp.status_code, 200)
        self.assertContains(edit_resp, 'media-remove-btn', count=4)

        # Remove only the first image
        resp_img = self.client.post(
            reverse('entry_delete_media', kwargs={'pk': entry.pk}),
            data=json.dumps({'media_type': 'image', 'image_id': img1.pk}),
            content_type='application/json',
        )
        self.assertEqual(resp_img.status_code, 200)
        self.assertEqual(resp_img.json()['status'], 'success')
        self.assertFalse(JournalImage.objects.filter(pk=img1.pk).exists())
        self.assertTrue(JournalImage.objects.filter(pk=img2.pk).exists())

        # Remove audio
        resp_audio = self.client.post(
            reverse('entry_delete_media', kwargs={'pk': entry.pk}),
            data=json.dumps({'media_type': 'audio'}),
            content_type='application/json',
        )
        self.assertEqual(resp_audio.status_code, 200)
        entry.refresh_from_db()
        self.assertFalse(bool(entry.audio))
        self.assertTrue(bool(entry.video))

        # Remove video
        resp_video = self.client.post(
            reverse('entry_delete_media', kwargs={'pk': entry.pk}),
            data=json.dumps({'media_type': 'video'}),
            content_type='application/json',
        )
        self.assertEqual(resp_video.status_code, 200)
        entry.refresh_from_db()
        self.assertFalse(bool(entry.video))

    def test_topic_remove_individual_media_and_ownership_check(self):
        topic = Topic.objects.create(
            user=self.user,
            title='Media Topic',
            content='<p>Details</p>',
            audio=SimpleUploadedFile('topic_audio.mp3', b'a-data', content_type='audio/mpeg'),
            video=SimpleUploadedFile('topic_video.mp4', b'v-data', content_type='video/mp4'),
        )
        img = TopicImage.objects.create(
            topic=topic,
            image=SimpleUploadedFile('pic.png', b'p-data', content_type='image/png'),
        )

        # Other user cannot delete
        self.client.force_login(self.other_user)
        forbidden_resp = self.client.post(
            reverse('topic_delete_media', kwargs={'pk': topic.pk}),
            data=json.dumps({'media_type': 'image', 'image_id': img.pk}),
            content_type='application/json',
        )
        self.assertEqual(forbidden_resp.status_code, 404)
        self.assertTrue(TopicImage.objects.filter(pk=img.pk).exists())

        # Owner can delete image and audio
        self.client.force_login(self.user)
        ok_img = self.client.post(
            reverse('topic_delete_media', kwargs={'pk': topic.pk}),
            data=json.dumps({'media_type': 'image', 'image_id': img.pk}),
            content_type='application/json',
        )
        self.assertEqual(ok_img.status_code, 200)
        self.assertFalse(TopicImage.objects.filter(pk=img.pk).exists())

        ok_audio = self.client.post(
            reverse('topic_delete_media', kwargs={'pk': topic.pk}),
            data=json.dumps({'media_type': 'audio'}),
            content_type='application/json',
        )
        self.assertEqual(ok_audio.status_code, 200)
        topic.refresh_from_db()
        self.assertFalse(bool(topic.audio))
        self.assertTrue(bool(topic.video))
