from datetime import datetime
from app import db

class Download(db.Model):
    """Stores every successful download for history display."""
    __tablename__ = "downloads"

    id         = db.Column(db.Integer,     primary_key=True)
    url        = db.Column(db.Text,        nullable=False)
    platform   = db.Column(db.String(60),  nullable=False, default="Unknown")
    title      = db.Column(db.String(300), nullable=True)
    thumbnail  = db.Column(db.Text,        nullable=True)   # remote thumbnail URL
    duration   = db.Column(db.String(20),  nullable=True)   # e.g. "3:42"
    filesize   = db.Column(db.String(30),  nullable=True)   # human-readable
    media_type = db.Column(db.String(10),  default="video") # "video" | "audio"
    created_at = db.Column(db.DateTime,    default=datetime.utcnow)

    def to_dict(self):
        return {
            "id":         self.id,
            "url":        self.url,
            "platform":   self.platform,
            "title":      self.title or "Untitled",
            "thumbnail":  self.thumbnail,
            "duration":   self.duration,
            "filesize":   self.filesize,
            "media_type": self.media_type,
            "created_at": self.created_at.strftime("%d %b %Y, %H:%M"),
        }
