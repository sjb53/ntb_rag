# 🚀 Quick Reference - Phase 1 Features

## Start the App
```bash
# Terminal 1
./start_api.sh

# Terminal 2
cd src/frontend && streamlit run app.py

# Open: http://localhost:8501
```

---

## 🎯 Features at a Glance

| Feature | Location | What It Does |
|---------|----------|--------------|
| **Example Prompts** | Welcome screen | 6 clickable questions to start |
| **Destination Cards** | Welcome screen | 6 destinations with images |
| **Chat History** | Sidebar | View & export conversations |
| **Loading Animation** | Chat area | Shows progress during API calls |
| **FAQ Section** | Resources tab | 10 common questions answered |
| **New Chat** | Sidebar | Clear chat & start fresh |
| **Export History** | Sidebar | Download chat as .txt |

---

## 📍 Where to Find Things

### Welcome Screen (First Visit)
- Example prompts (6 buttons)
- Destination cards (6 cards with images)

### Sidebar (Always Visible)
- Trip Preferences
- Chat History (after chatting)
- Quick Tools (New Chat, Show Map)
- Export options

### Main Tabs
1. **💬 Chat Guide** - Main chat interface
2. **🗺️ Itinerary Builder** - Generate itineraries
3. **📚 Resources** - FAQ + links + checklists
4. **ℹ️ About** - Project information

---

## 🎨 Visual Elements

### Colors
- Blue: `#2563eb` (primary)
- Purple: `#667eea` (accents)
- Gray: `#4b5563` (text)

### Animations
- Loading: Pulse effect
- Hover: Lift up 5px
- Transitions: 0.2s smooth

---

## 💡 Example Prompts

1. 🏔️ Plan a 10-day trek to Everest Base Camp
2. 🏛️ Show me cultural sites in Kathmandu Valley
3. 🎒 Budget-friendly 7-day Nepal itinerary
4. 🌄 Best time to visit Annapurna Circuit
5. 🐘 Wildlife safari in Chitwan National Park
6. 🧘 Spiritual retreats and meditation centers

---

## 🖼️ Destinations

1. **Everest Base Camp** - Trekking, 12-14 days, Challenging
2. **Annapurna Circuit** - Trekking, 15-20 days, Moderate
3. **Kathmandu Valley** - Cultural, 3-5 days, Easy
4. **Pokhara** - Adventure, 3-4 days, Easy-Moderate
5. **Chitwan National Park** - Wildlife, 2-3 days, Easy
6. **Lumbini** - Spiritual, 1-2 days, Easy

---

## ❓ FAQ Topics

1. Visa requirements
2. Best time to visit
3. Cost estimates
4. Travel insurance
5. Safety for solo travelers
6. Trekking permits
7. Guide requirements
8. Altitude sickness
9. Currency and payments
10. Vaccinations

---

## 🔧 Quick Actions

### Start New Chat
Sidebar → "📋 New Chat"

### Export History
Sidebar → "💬 Chat History" → "📥 Export History"

### Save Preferences
Sidebar → "🎯 Trip Preferences" → "💾 Save Preferences"

### Generate Itinerary
"🗺️ Itinerary Builder" tab → Fill form → "✨ Generate"

### Check FAQ
"📚 Resources" tab → Scroll to FAQ → Click to expand

---

## 🐛 Troubleshooting

### Images not loading?
- Check internet connection
- Images will fallback to text

### API not responding?
```bash
curl http://localhost:8000/api/v1/health
```

### Chat history empty?
- Have at least one conversation first

### Welcome screen not showing?
- Click "📋 New Chat" in sidebar

---

## 📱 Keyboard Shortcuts

- `Enter` - Send message
- `Ctrl+R` - Refresh page
- `Ctrl+Shift+M` - Toggle mobile view (DevTools)
- `F12` - Open DevTools

---

## 📊 Performance

- Page load: 1-2 seconds
- Image load: 0.5-1 second each
- Chat response: 2-5 seconds
- Itinerary: 3-8 seconds

---

## 📚 Documentation

- `QUICK_WINS_GUIDE.md` - Feature details
- `PHASE1_IMPLEMENTATION_SUMMARY.md` - Technical info
- `VISUAL_GUIDE.md` - UI mockups
- `TEST_PHASE1.md` - Testing guide
- `PHASE1_COMPLETE.md` - Overall summary

---

## 🎯 Test Checklist

- [ ] Welcome screen displays
- [ ] Example prompts work
- [ ] Destination cards work
- [ ] Chat history saves
- [ ] Export works
- [ ] Loading animations show
- [ ] FAQ expands
- [ ] New chat clears
- [ ] Preferences save
- [ ] Mobile view works

---

## 🚀 Next Phase

Phase 2 will add:
1. Interactive maps
2. Cost calculator
3. PDF export
4. Weather API
5. User profiles

---

**Quick Start**: `./start_api.sh` + `streamlit run src/frontend/app.py`

**Test**: Follow `TEST_PHASE1.md`

**Help**: Check documentation files

---

Made with ❤️ for Nepal Tourism RAG Guide
