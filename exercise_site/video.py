"""Validate YouTube references and construct timestamped player links."""
from dataclasses import asdict, dataclass
import re
from urllib.parse import parse_qs, urlencode, urlparse

VIDEO_ID = re.compile(r"[A-Za-z0-9_-]{11}\Z")
PLAYLIST_ID = re.compile(r"[A-Za-z0-9_-]{10,150}\Z")


def seconds(value: object) -> int:
    """Convert nonnegative integer seconds or a quoted MM:SS/HH:MM:SS value."""
    if type(value) is int and value >= 0:
        return value
    if isinstance(value, str) and re.fullmatch(r"\d+(:[0-5]\d){1,2}", value):
        result = 0
        for part in value.split(":"):
            result = result * 60 + int(part)
        return result
    raise ValueError(f"Invalid time {value!r}; use seconds or a quoted MM:SS / HH:MM:SS.")


def clock(value: int) -> str:
    """Format an integer timestamp for a button label."""
    hours, remainder = divmod(value, 3600)
    minutes, secs = divmod(remainder, 60)
    return f"{hours}:{minutes:02d}:{secs:02d}" if hours else f"{minutes}:{secs:02d}"


def youtube_reference(value: str, playlist: bool = False) -> str:
    """Accept a YouTube ID or a supported HTTPS YouTube URL; return its ID."""
    pattern = PLAYLIST_ID if playlist else VIDEO_ID
    if pattern.fullmatch(value):
        return value
    parsed = urlparse(value)
    host = parsed.hostname
    if parsed.scheme != "https" or host not in {
        "youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be", "www.youtube-nocookie.com"
    } or parsed.username or parsed.password or parsed.port not in {None, 443}:
        raise ValueError("Use a YouTube ID or an HTTPS youtube.com/youtu.be URL.")
    if playlist:
        candidate = parse_qs(parsed.query).get("list", [""])[0]
    elif host == "youtu.be":
        candidate = parsed.path.strip("/")
    elif parsed.path == "/watch":
        candidate = parse_qs(parsed.query).get("v", [""])[0]
    elif re.match(r"^/(embed|shorts|live)/", parsed.path):
        candidate = parsed.path.split("/")[2]
    else:
        candidate = ""
    if not pattern.fullmatch(candidate):
        raise ValueError("A valid YouTube video/playlist ID was not found in that link.")
    return candidate


@dataclass(frozen=True)
class Video:
    """Store a normalized reference and its optional demonstration boundaries."""
    video_id: str
    start: int = 0
    end: int | None = None

    def watch_url(self) -> str:
        """Open YouTube at the start; YouTube's watch page does not enforce end."""
        return "https://www.youtube.com/watch?" + urlencode({"v": self.video_id, "t": self.start})

    def embed_url(self) -> str:
        """Build a privacy-enhanced player that starts and optionally ends at a point."""
        params = {"start": self.start, "playsinline": 1, "autoplay": 1, "rel": 0}
        if self.end is not None:
            params["end"] = self.end
        return f"https://www.youtube-nocookie.com/embed/{self.video_id}?{urlencode(params)}"

    def as_json(self) -> dict:
        """Export data and generated links for reuse in browser tools."""
        return {**asdict(self), "watch_url": self.watch_url(), "embed_url": self.embed_url()}


def parse_video(raw: object) -> Video | None:
    """Normalize an optional YAML video mapping; time fields override URL timestamps."""
    if raw is None:
        return None
    if not isinstance(raw, dict) or set(raw) - {"url", "start", "end"}:
        raise ValueError("video must contain only url, start, and optional end.")
    url = raw.get("url")
    if not isinstance(url, str) or not url:
        raise ValueError("video.url must be a YouTube ID or URL.")
    # Avoid silently using 0 when a user pasted a timestamped URL but forgot start.
    query = parse_qs(urlparse(url).query)
    start = raw.get("start")
    if start is None:
        stamp = query.get("t", query.get("start", ["0"]))[0]
        if re.fullmatch(r"\d+", stamp):
            start = int(stamp)
        elif re.fullmatch(r"(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?", stamp) and stamp:
            match = re.fullmatch(r"(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?", stamp)
            start = sum(int(x or 0) * scale for x, scale in zip(match.groups(), (3600, 60, 1)))
        else:
            raise ValueError("Set video.start explicitly for this URL timestamp.")
    begin = seconds(start)
    end = seconds(raw["end"]) if raw.get("end") is not None else None
    if end is not None and end <= begin:
        raise ValueError("video.end must be after video.start (both measured from video beginning).")
    return Video(youtube_reference(url), begin, end)


def playlist_urls(value: str) -> tuple[str, str]:
    """Construct ordinary and embedded playlist URLs from a supplied reference."""
    playlist_id = youtube_reference(value, playlist=True)
    return (
        "https://www.youtube.com/playlist?" + urlencode({"list": playlist_id}),
        "https://www.youtube-nocookie.com/embed/videoseries?" + urlencode({"list": playlist_id, "playsinline": 1, "autoplay": 1}),
    )
