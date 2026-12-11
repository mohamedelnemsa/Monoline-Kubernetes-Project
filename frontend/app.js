const API = '/api';

async function submitForm(form, endpoint, statusElement, successMessage) {
  const button = form.querySelector('button[type="submit"]');
  const data = Object.fromEntries(new FormData(form).entries());
  statusElement.textContent = 'Sending...';
  button.disabled = true;
  try {
    const response = await fetch(`${API}${endpoint}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || 'Something went wrong.');
    statusElement.textContent = successMessage;
    form.reset();
  } catch (error) {
    statusElement.textContent = error.message || 'Could not connect to the server.';
  } finally {
    button.disabled = false;
  }
}

document.getElementById('contact-form')?.addEventListener('submit', (event) => {
  event.preventDefault();
  submitForm(event.currentTarget, '/contact', document.getElementById('contact-status'), 'Thanks! Your message has been saved.');
});

document.getElementById('subscribe-form')?.addEventListener('submit', (event) => {
  event.preventDefault();
  submitForm(event.currentTarget, '/subscribe', document.getElementById('subscribe-status'), 'You are subscribed successfully!');
});
