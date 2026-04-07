function validateForm(event) {
    event.preventDefault();
    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;
    const errorMessage = document.getElementById('error-message');

    if (username === '' || password === '') {
        errorMessage.textContent = 'All fields are required.';
        return;
    }

    // Send a POST request to the backend
    fetch('/login', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ username, password })
    })
    .then(response => {
        if (response.ok) {
            errorMessage.textContent = '';
            // alert('Login successful!');
            window.location.href='/chatbot'
            // Redirect to a new page or perform other actions upon successful login
            
        } else {
            errorMessage.textContent = 'Invalid username or password.';
        }
    })
    .catch(error => {
        console.error('Error:', error);
        errorMessage.textContent = error;
    });
}

document.getElementById('loginForm').addEventListener('submit', validateForm);
  

