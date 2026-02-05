

const form = document.getElementById('loginForm');
const errorDiv = document.getElementById('error');
const baseUrl = `http://127.0.0.1:8000/chatbot/api/v1/`
const loginRedirect = `${baseUrl}api/v1/dash/chat`

form.addEventListener('submit', async (e) => {
    e.preventDefault();
    errorDiv.textContent = '';

    const email = document.getElementById('email').value;
    const password = document.getElementById('password').value;

    try {
        const res = await fetch(`${baseUrl}/auth/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ email, password })
        });

        if (!res.ok) {
            const errData = await res.json();
            errorDiv.textContent = errData.detail || 'Login failed';
            return;
        }

        const data = await res.json();
        // Save session info in localStorage
        localStorage.setItem('session', JSON.stringify(data));

        // Redirect or show success
        alert('Login successful!');
        window.location.href = loginRedirect; // change to your desired page
    } catch (err) {
        console.error(err);
        errorDiv.textContent = 'An error occurred. Try again.';
    }
});