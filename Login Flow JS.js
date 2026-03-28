// Step 1: Login
fetch('/login', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({username, password})
})

// Step 2: Verify OTP
fetch('/verify-otp', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({username, otp})
})
.then(res => res.json())
.then(data => {
  localStorage.setItem("token", data.token);
});