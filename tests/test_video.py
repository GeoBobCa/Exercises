"""Test timestamp semantics and supported YouTube references."""
import unittest
from exercise_site.video import seconds, parse_video, youtube_reference, playlist_urls

VIDEO = 'vbXJGR4zd4o'


class VideoTests(unittest.TestCase):
    """Protect the links that users rely on at exercise time."""

    def test_time_formats(self):
        """Convert integer seconds and quoted minute/hour timestamps."""
        self.assertEqual(seconds(155), 155)
        self.assertEqual(seconds('2:35'), 155)
        self.assertEqual(seconds('1:02:35'), 3755)

    def test_bad_times(self):
        """Reject negative, boolean, and malformed time values."""
        for value in (-1, True, '2:99', '12', 1.5, None):
            with self.subTest(value=value), self.assertRaises(ValueError):
                seconds(value)

    def test_pasted_timestamp_and_explicit_override(self):
        """Honor a pasted URL timestamp unless the author supplies start."""
        self.assertEqual(parse_video({'url': f'https://youtu.be/{VIDEO}?t=2m35s'}).start, 155)
        self.assertEqual(parse_video({'url': f'https://youtube.com/watch?v={VIDEO}&t=155'}).start, 155)
        self.assertEqual(parse_video({'url': f'https://youtu.be/{VIDEO}?t=155', 'start': 10}).start, 10)

    def test_end_is_absolute(self):
        """Use an absolute end time in the embedded player, not a duration."""
        video = parse_video({'url': VIDEO, 'start': '2:35', 'end': '3:00'})
        self.assertIn('start=155', video.embed_url())
        self.assertIn('end=180', video.embed_url())
        self.assertIn('t=155', video.watch_url())
        with self.assertRaises(ValueError):
            parse_video({'url': VIDEO, 'start': 100, 'end': 90})

    def test_reject_foreign_host_and_path_tricks(self):
        """Only generate players from supported YouTube references."""
        for value in ('https://youtube.com.evil.test/watch?v='+VIDEO, 'javascript:alert(1)', 'https://youtu.be/../../bad'):
            with self.subTest(value=value), self.assertRaises(ValueError):
                youtube_reference(value)

    def test_supported_url_shapes(self):
        """Normalize watch, short, shorts, live, and embed links."""
        for url in (f'https://youtube.com/watch?v={VIDEO}', f'https://youtu.be/{VIDEO}', f'https://youtube.com/shorts/{VIDEO}', f'https://youtube.com/live/{VIDEO}', f'https://www.youtube-nocookie.com/embed/{VIDEO}'):
            self.assertEqual(youtube_reference(url), VIDEO)

    def test_playlist_reference(self):
        """Create both watch and embed URLs without a YouTube API key."""
        watch, embed = playlist_urls('https://youtube.com/playlist?list=PLexample123456')
        self.assertIn('list=PLexample123456', watch)
        self.assertIn('/embed/videoseries?', embed)
