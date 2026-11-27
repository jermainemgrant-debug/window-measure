# window-measure - READY TO TEST!

## ✅ Servers Are Running

**Backend API:** http://localhost:8000
**Frontend Web App:** http://localhost:5500

Both servers are currently running in the background.

---

## 🚀 How to Test Right Now

### Option 1: Test on Your Computer (Desktop/Laptop)

1. **Open your browser**
2. **Go to:** http://localhost:5500
3. **Allow camera access** when prompted
4. **Print the marker card:** Click the link on the first screen
5. **Follow the app instructions** to photograph and measure

### Option 2: Test on Your Phone (Same WiFi)

Your computer's local IP addresses:
- **192.168.100.64** (likely your WiFi address)
- **172.28.128.1** (possibly WSL or virtual network)

**Steps:**
1. **Make sure your phone is on the SAME WiFi network** as your computer
2. **On your phone, open browser** (Chrome or Safari)
3. **Go to:** http://192.168.100.64:5500
4. **If that doesn't work, try:** http://172.28.128.1:5500
5. **Allow camera access** when prompted
6. **Print the marker card** (or display the PDF on another screen)
7. **Test the measurement flow!**

---

## 📝 Testing Checklist

### Before You Start
- [ ] Printer ready (for marker card)
- [ ] Window or door opening to measure
- [ ] Phone/camera available
- [ ] Both servers running (they are!)

### First Test Run
- [ ] Marker card printed at **100% scale** (use ruler on card to verify)
- [ ] Photo captures entire opening + marker card
- [ ] All corners/points visible in photo
- [ ] Tapped all required points (4 for rectangle, 5 for arch)
- [ ] Got measurement results!

### Verify Results
- [ ] Dimensions shown in millimeters (mm)
- [ ] Confidence score displayed
- [ ] Annotated image shows your tapped points
- [ ] Results make sense vs. actual window size

---

## 🐛 Troubleshooting

### Camera Not Working on Phone
**Problem:** Browser says "Camera access denied" or doesn't ask for permission

**Solutions:**
1. **Use HTTPS:** Camera requires secure connection on mobile
   - Run the backend through ngrok (see QUICK_TEST_GUIDE.md)
   - Or deploy to Replit/Vercel (free)

2. **Check browser settings:**
   - Chrome: Settings → Privacy → Camera → Allow for this site
   - Safari: Settings → Safari → Camera → Allow

3. **Try a different browser:**
   - Chrome (recommended)
   - Safari (iOS)
   - Firefox

### Can't Connect on Phone
**Problem:** http://192.168.100.64:5500 doesn't load

**Check:**
1. **Same WiFi?** Phone and computer must be on same network
2. **Firewall:** Windows Firewall might be blocking port 5500
   - Run: `New-NetFirewallRule -DisplayName "Python HTTP Server" -Direction Inbound -LocalPort 5500 -Protocol TCP -Action Allow`
3. **Try the other IP:** http://172.28.128.1:5500

### "Marker Not Found" Error
**Problem:** App says it can't find the ArUco marker

**Solutions:**
1. **Print at 100% scale** - this is critical!
   - Open marker-card.html
   - Print settings: "Actual Size" or "100%" (NOT "Fit to Page")
   - Use the ruler on the printed card to verify

2. **Make entire marker visible:**
   - All 4 black squares must be in frame
   - Include white border around marker
   - Don't crop marker edges

3. **Better lighting:**
   - Avoid glare on marker
   - Don't photograph in shadows
   - Natural light works best

4. **Hold phone straight:**
   - Face the opening directly (not at an angle)
   - Keep phone level
   - Don't tilt left/right

### Measurement Seems Wrong
**Problem:** Results don't match real window size

**Check:**
1. **Marker size:** Default is 100mm. If you scaled the print:
   - Measure actual printed marker with ruler
   - Note: The app currently uses 100mm default

2. **Point placement:**
   - Tap exactly at corners (not edges of trim/frame)
   - For arches: springline is where curve starts, not random point

3. **Photo quality:**
   - Must be clear, not blurry
   - All points visible and in focus
   - Marker not distorted/wrinkled

---

## 📱 Testing Without a Window

Don't have a real window? Test with:
1. **Door frame** - any rectangular opening works
2. **Picture frame** on wall
3. **Book cover** - place marker on table, photograph book
4. **Computer monitor** - measure screen dimensions

Just need something rectangular with 4 corners + the marker card visible!

---

## 🎯 What to Look For (Client Demo Prep)

As you test, note:
- **Speed:** How long from photo to results?
- **Accuracy:** How close to real measurements?
- **Ease of use:** Can someone do this without instructions?
- **Error handling:** What happens with bad photos?
- **Mobile UX:** Does it feel professional on phone?

These will inform the sales pitch!

---

## 🛑 To Stop the Servers

When you're done testing:

```bash
# Find the process IDs
ps aux | grep -E "(uvicorn|http.server)"

# Kill them
kill <PID1> <PID2>
```

Or just close this terminal/restart your computer.

---

## 📈 Next Steps After Testing

Once you confirm it works:

1. **Collect test results** - screenshot measurements vs. real sizes
2. **Create demo video** - record screen capture on phone
3. **Deploy to free hosting** - Replit or Vercel (see DEPLOYMENT_GUIDE.md)
4. **Build landing page** - showcase the ArUco detection
5. **First client outreach** - target Jamaican window fabricators

---

## 💡 Tips for Best Results

1. **Lighting:** Natural daylight > artificial light
2. **Distance:** Stand 3-5 feet back from opening
3. **Framing:** Leave margin around all edges
4. **Marker placement:** Center of opening, flat against wall
5. **Multiple shots:** Take 2-3 photos, use best one

---

**Current Status:**
- ✅ Backend running on port 8000
- ✅ Frontend running on port 5500
- ✅ Ready to test from http://localhost:5500
- ✅ Ready to test from phone at http://192.168.100.64:5500

**Start testing now!**
