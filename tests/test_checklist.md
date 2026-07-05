# VideoDrop — Manual Test Checklist

## ✅ Core Functionality
- [ ] Paste a YouTube URL → Preview appears with title + thumbnail
- [ ] Click "Download Video" → Progress bar runs → Success message shown
- [ ] Click "Audio Only" → MP3 downloaded and saved
- [ ] Visit /history → Downloaded items appear in grid
- [ ] Click "Clear All" on history page → List empties
- [ ] GET /api/health returns `{"status":"ok"}`

## ✅ Validation Tests
- [ ] Submit empty URL → Error: "Please paste a video URL"
- [ ] Submit `notaurl` → Error: "URL must start with http"
- [ ] Submit unsupported site URL → Error about unsupported URL
- [ ] Submit a private video URL → Appropriate error message

## ✅ UI / UX
- [ ] Paste button works (requires clipboard permission)
- [ ] Press Enter in URL field → triggers Preview
- [ ] Toast notifications appear and auto-dismiss
- [ ] Progress bar animates during download
- [ ] "Download another" button resets the form cleanly

## ✅ Edge Cases
- [ ] Very long video title — truncated cleanly in UI
- [ ] Video with no thumbnail — placeholder shown
- [ ] Extremely short URL (youtu.be/xyz) — works correctly
- [ ] Duplicate download of same URL — works, adds second history entry
- [ ] Network disconnected mid-download — error toast shown

## ✅ Mobile Testing (resize browser to 375px width)
- [ ] Navbar collapses to hamburger menu
- [ ] Hamburger opens drawer correctly
- [ ] Drawer closes on outside click
- [ ] URL input field usable on mobile
- [ ] Preview area stacks vertically
- [ ] Download buttons full width
- [ ] History grid is single column
- [ ] Toast appears top-right and is readable

## ✅ API Testing (use Postman or curl)
```bash
# Health check
curl http://localhost:5000/api/health

# Get info
curl -X POST http://localhost:5000/api/info \
  -H "Content-Type: application/json" \
  -d '{"url":"https://youtu.be/dQw4w9WgXcQ"}'

# Download video
curl -X POST http://localhost:5000/api/download \
  -H "Content-Type: application/json" \
  -d '{"url":"https://youtu.be/dQw4w9WgXcQ","audio_only":false}'

# Download audio
curl -X POST http://localhost:5000/api/download \
  -H "Content-Type: application/json" \
  -d '{"url":"https://youtu.be/dQw4w9WgXcQ","audio_only":true}'

# Get history
curl http://localhost:5000/api/history

# Clear history
curl -X DELETE http://localhost:5000/api/history
```
