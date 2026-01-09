"""Simple login test to see what's happening"""
import requests

# Test if server is responding
try:
    print("Testing server connectivity...")
    response = requests.get('http://localhost:5000/login')
    print(f"✓ Server is responding")
    print(f"  Status Code: {response.status_code}")
    print(f"  Content-Type: {response.headers.get('Content-Type')}")
    
    # Check if form is present
    if 'form' in response.text.lower():
        print(f"✓ Login form found in page")
    else:
        print(f"✗ Login form NOT found in page")
    
    # Check if CSRF token is present
    if 'csrf_token' in response.text.lower():
        print(f"✓ CSRF token found")
    else:
        print(f"✗ CSRF token NOT found")
    
    # Try to login
    print("\n" + "="*50)
    print("Testing login POST request...")
    print("="*50)
    
    # Get CSRF token from the page
    import re
    csrf_match = re.search(r'name="csrf_token".*?value="([^"]+)"', response.text)
    
    if csrf_match:
        # Attempt login
        session = requests.Session()
        response = session.get('http://localhost:5000/login')  # Get cookies and new token

        csrf_match = re.search(r'name="csrf_token".*?value="([^"]+)"', response.text)
        if not csrf_match:
            print("✗ Could not extract CSRF token from session request")
            exit(1)

        csrf_token = csrf_match.group(1)
        print(f"✓ CSRF token extracted: {csrf_token[:20]}...")
        
        login_data = {
            'email': 'admin@cybershield.local',
            'password': 'Admin@123',
            'csrf_token': csrf_token,
            'remember_me': False,
            'submit': 'Login'
        }
        
        response = session.post('http://localhost:5000/login', data=login_data, allow_redirects=False)
        print(f"\nLogin POST Response:")
        print(f"  Status Code: {response.status_code}")
        print(f"  Redirect Location: {response.headers.get('Location', 'None')}")
        
        if response.status_code == 302:
            print(f"\n✓ LOGIN SUCCESSFUL! Redirecting to: {response.headers.get('Location')}")
        else:
            print(f"\n✗ Login failed")
            if 'Invalid email or password' in response.text:
                print(f"  Error: Invalid credentials message shown")
            elif 'csrf' in response.text.lower():
                print(f"  Error: CSRF token issue")
    else:
        print(f"✗ Could not extract CSRF token")
        
except requests.exceptions.ConnectionError:
    print("✗ Cannot connect to server. Is it running on http://localhost:5000?")
except Exception as e:
    print(f"✗ Error: {e}")
