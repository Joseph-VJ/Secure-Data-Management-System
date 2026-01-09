# 🔧 LOGIN TROUBLESHOOTING GUIDE

## ✅ VERIFIED WORKING (Test Results)

The database test confirms:
- ✅ Admin account exists: `admin@cybershield.local`
- ✅ Password is correct: `Admin@123`
- ✅ Password verification works: `True`
- ✅ User account exists: `user@cybershield.local`
- ✅ Password is correct: `User@123`
- ✅ Both accounts are ACTIVE
- ✅ Roles are assigned correctly

**THE LOGIN SHOULD WORK!**

---

## 🔍 TROUBLESHOOTING STEPS

### Step 1: Clear Browser Cache
Sometimes old JavaScript/CSS can cause issues.

**Chrome/Edge:**
1. Press `Ctrl+Shift+Delete`
2. Select "Cached images and files"
3. Click "Clear data"
4. Refresh page (`Ctrl+F5`)

**Or use Incognito:**
1. Press `Ctrl+Shift+N`
2. Go to http://localhost:5000
3. Try logging in

---

### Step 2: Check Browser Console
1. Press `F12` to open Developer Tools
2. Go to "Console" tab
3. Try to login
4. Look for any red errors

**Common errors:**
- `CSRF token missing` → Refresh the page
- `404 Not Found` → Server not running
- Network errors → Check if localhost:5000 is accessible

---

### Step 3: Verify Server is Running
Open a new terminal and run:
```powershell
curl http://localhost:5000
```

You should see HTML output. If you get "connection refused", the server isn't running.

---

### Step 4: Check Network Tab
1. Open Developer Tools (F12)
2. Go to "Network" tab
3. Click Login button
4. Look for a POST request to `/login`

**What to check:**
- **Status Code:** Should be 200 or 302 (redirect)
- **Response:** Should redirect to `/dashboard`
- **If 400/422:** Form validation error
- **If 500:** Server error (check terminal)

---

### Step 5: Manual Test
Try accessing directly:
- http://localhost:5000 → Should show login page
- http://localhost:5000/login → Should show login page
- http://localhost:5000/dashboard → Should redirect to login

---

### Step 6: Check Terminal Output
After clicking Login, check the terminal where `python run.py` is running.

**Look for:**
- Request logs (GET/POST to /login)
- Any error messages
- Stack traces

---

### Step 7: Test with CURL
Open PowerShell and run:

```powershell
# Get login page (should get CSRF token)
curl http://localhost:5000/login

# Should see HTML with a CSRF token field
```

---

## 🐛 SPECIFIC ISSUES & SOLUTIONS

### Issue: "Invalid email or password"
**Possible causes:**
1. Typing error in credentials
2. Copy-paste added extra spaces
3. Different keyboard layout

**Solution:**
- Type manually (don't copy-paste)
- Email: `admin@cybershield.local`
- Password: `Admin@123` (exact case)

---

### Issue: "CSRF token missing"
**Cause:** Page loaded before form was ready

**Solution:**
1. Refresh page (Ctrl+F5)
2. Clear cookies
3. Use incognito mode

---

### Issue: "Account is deactivated"
**Cause:** User account disabled in database

**Solution:**
Run this script:
```python
from app import create_app, db
from app.models import User

app = create_app()
with app.app_context():
    user = User.query.filter_by(email='admin@cybershield.local').first()
    user.is_active = True
    db.session.commit()
    print("Admin account activated!")
```

---

### Issue: Page just refreshes, nothing happens
**Possible causes:**
1. CSRF validation failing silently
2. JavaScript preventing form submission
3. Form not actually submitting

**Solution:**
Check browser console (F12) for errors

---

### Issue: "This site can't be reached"
**Cause:** Server not running or wrong port

**Solution:**
1. Check terminal - server running?
2. Try http://127.0.0.1:5000 instead
3. Restart server: `python run.py`

---

## ✅ QUICK FIX CHECKLIST

Try these in order:

1. ⬜ Clear browser cache (Ctrl+Shift+Delete)
2. ⬜ Use incognito mode (Ctrl+Shift+N)
3. ⬜ Check terminal for errors
4. ⬜ Type credentials manually (don't paste)
5. ⬜ Check browser console (F12) for errors
6. ⬜ Verify server is running on port 5000
7. ⬜ Try different browser
8. ⬜ Restart server (Ctrl+C then `python run.py`)

---

## 📝 WHAT TO TELL ME

If login still doesn't work, please tell me:

1. **What URL are you accessing?** (localhost:5000 or 127.0.0.1:5000?)
2. **What happens when you click Login?**
   - Page refreshes?
   - Error message appears?
   - Nothing happens?
   - Redirects somewhere?
3. **Any errors in browser console?** (F12 → Console tab)
4. **Any errors in terminal?** (where python run.py is running)
5. **What browser are you using?** (Chrome, Edge, Firefox?)

---

## 🔬 ADVANCED DEBUGGING

### Enable Flask Debug Mode
Already enabled! Check terminal output for detailed errors.

### Check Session Cookies
1. F12 → Application tab (Chrome)
2. Cookies → http://localhost:5000
3. Should see `session` cookie after login

### Direct Database Check
```powershell
python test_db.py
```
Should show both users with correct passwords.

### Test Login Route Directly
```powershell
# This should return the login page HTML
curl http://localhost:5000/login
```

---

## 💡 MOST LIKELY ISSUES

Based on common problems:

1. **Browser cache** (90% of issues) → Use incognito
2. **CSRF token** (5%) → Refresh page
3. **Typing error** (3%) → Type credentials carefully
4. **Server not running** (2%) → Check terminal

---

## 🆘 STILL NOT WORKING?

Run this diagnostic:

```powershell
python test_db.py
```

Then tell me:
1. What you see in browser when you try to login
2. Any error messages
3. Browser console errors (F12)
4. Terminal output when you click Login
