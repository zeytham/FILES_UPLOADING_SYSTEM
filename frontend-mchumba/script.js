const BASE_URL = "http://localhost:5000";

// Session management in browser
function setLoggedIn(val) {
  sessionStorage.setItem('loggedIn', val ? '1' : '');
}
function isLoggedIn() {
  return sessionStorage.getItem('loggedIn') === '1';
}

// Handle login
async function handleLogin(e) {
  e.preventDefault();
  const username = document.getElementById('login-username').value;
  const password = document.getElementById('login-password').value;
  const form = new FormData();
  form.append('username', username);
  form.append('password', password);

  try {
    const res = await fetch(`${BASE_URL}/login`, {
      method: 'POST',
      credentials: 'include',
      body: form
    });
    const data = await res.json();
    if (data.success) {
      setLoggedIn(true);
      location.reload();
    } else {
      alert('Login failed: ' + data.message);
      setLoggedIn(false);
    }
  } catch (err) {
    alert('Network or server error: ' + err.message);
    setLoggedIn(false);
  }
}

// Logout
async function handleLogout() {
  try {
    await fetch(`${BASE_URL}/logout`, {
      credentials: 'include'
    });
  } catch (err) {
    // Even if logout fails, proceed to clear session
  }
  setLoggedIn(false);
  location.reload();
}

// Show login form
function showLoginForm() {
  document.getElementById('main-content').innerHTML = `
    <h2>Login</h2>
    <form id="login-form">
      <input type="text" id="login-username" placeholder="Username" required />
      <input type="password" id="login-password" placeholder="Password" required />
      <button type="submit">Login</button>
    </form>
  `;
  document.getElementById('login-form').addEventListener('submit', handleLogin);
}

// Load files for year
async function loadFiles(year) {
  try {
    const res = await fetch(`${BASE_URL}/files?year=${year}`, {
      credentials: 'include'
    });
    if (!res.ok) {
      if (res.status === 401) {
        setLoggedIn(false);
        showLoginForm();
      }
      return [];
    }
    return await res.json();
  } catch (err) {
    alert('Network error fetching files');
    return [];
  }
}

// File upload handler
async function uploadFile(e, year) {
  e.preventDefault();
  const form = document.getElementById('upload-form');
  const formData = new FormData(form);
  formData.append('year', year);

  try {
    const res = await fetch(`${BASE_URL}/upload`, {
      method: 'POST',
      credentials: 'include',
      body: formData
    });
    const data = await res.json();
    if (data.success) {
      alert('Upload successful!');
      showYearPage(year);
    } else {
      alert('Upload failed: ' + data.message);
    }
  } catch (err) {
    alert('Network error during upload');
  }
}

// Function ya kufuta file
async function deleteFile(year, filename, liElem) {
  if (!confirm('Are you sure you want to delete this file?')) return;
  try {
    const res = await fetch(`${BASE_URL}/delete/${year}/${filename}`, {
      method: 'DELETE',
      credentials: 'include'
    });
    const data = await res.json();
    if (data.success) {
      alert('File deleted successfully!');
      if (liElem) liElem.remove();
    } else {
      alert('Delete failed: ' + data.message);
    }
  } catch (err) {
    alert('Network error during delete');
  }
}

// Render year page
async function showYearPage(year) {
  let files = [];
  try {
    files = await loadFiles(year);
  } catch (err) {
    setLoggedIn(false);
    showLoginForm();
    return;
  }
  document.getElementById('main-content').innerHTML = `
    <h2>${year.charAt(0).toUpperCase() + year.slice(1)} Year Files</h2>
    <button onclick="handleLogout()">Logout</button>
    <form id="upload-form" enctype="multipart/form-data">
      <input name="title" type="text" placeholder="File Title" required />
      <textarea name="description" placeholder="Small Description" required></textarea>
      <input name="file" type="file" required />
      <button type="submit">Upload File</button>
    </form>
    <h3>Uploaded Files</h3>
    <ul class="file-list">
      ${files.map(f => `
        <li>
          <b>${f.title}</b><br>
          <small>${f.description}</small><br>
          <a href="${BASE_URL}/download/${year}/${f.filename}" target="_blank">Download</a>
          <button class="delete-btn" data-filename="${f.filename}" data-year="${year}">Delete</button>
        </li>
      `).join("")}
    </ul>
    <p>
      <a href="first-year.html">First Year</a> | 
      <a href="second-year.html">Second Year</a> | 
      <a href="third-year.html">Third Year</a>
    </p>
  `;
  document.getElementById('upload-form').addEventListener('submit', (e) => uploadFile(e, year));

  // Ongeza event listeners kwa delete buttons
  document.querySelectorAll('.delete-btn').forEach(btn => {
    btn.addEventListener('click', function() {
      const filename = this.getAttribute('data-filename');
      const year = this.getAttribute('data-year');
      const liElem = this.closest('li');
      deleteFile(year, filename, liElem);
    });
  });
}

// Main page router
function pageInit(year) {
  if (!isLoggedIn()) {
    showLoginForm();
    return;
  }
  showYearPage(year);
}
window.handleLogout = handleLogout;