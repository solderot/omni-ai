<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<title>Omni AI</title>
<link rel="icon" href="icon.png">
<style>
  * { margin:0; padding:0; box-sizing:border-box; }
  html, body { height: 100%; background: #0b0713; }
  body {
    font-family: Arial, sans-serif;
    color: #fff;
    height: 100dvh;
    display: flex;
    flex-direction: row;
    overflow: hidden;
  }
  body.light { background: #f5f5f7; color: #111; }
  .sidebar {
    width: 220px;
    background: #08050f;
    padding: 15px;
    display: flex;
    flex-direction: column;
    gap: 10px;
    overflow-y: auto;
    border-right: 1px solid #1a1328;
    transition: transform 0.25s ease;
    z-index: 10;
  }
  body.light .sidebar { background: #e8e8ef; border-right: 1px solid #ccc; }
  .sidebar button {
    background: #a855f7;
    border: none;
    color: #fff;
    padding: 10px;
    border-radius: 10px;
    cursor: pointer;
    font-weight: bold;
  }
  .chat-item {
    padding: 8px;
    border-radius: 8px;
    cursor: pointer;
    background: #1a1328;
    font-size: 12px;
    color: #c7c7d1;
    transition: 0.2s;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  body.light .chat-item { background: #fff; color: #333; }
  .chat-item:hover { background: #2a1f3d; color: #fff; }
  .main {
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 12px;
    overflow: hidden;
    min-width: 0;
  }
  .header {
    width: 100%;
    max-width: 700px;
    display: flex;
    align-items: center;
    margin-bottom: 6px;
    gap: 8px;
  }
  .menu-btn {
    display: none;
    background: #1a1328;
    border: 1px solid #2a1f3d;
    color: #fff;
    padding: 8px 12px;
    border-radius: 10px;
    font-size: 18px;
    cursor: pointer;
  }
  body.light .menu-btn { background: #fff; color: #111; border-color: #ccc; }
  .top-bar {
    width: 100%;
    max-width: 700px;
    display: flex;
    justify-content: space-between;
    gap: 8px;
    margin-bottom: 8px;
    flex-wrap: wrap;
  }
  select, .btn-small {
    background: #1a1328;
    color: #c7c7d1;
    border: 1px solid #2a1f3d;
    border-radius: 10px;
    padding: 6px 10px;
    font-size: 12px;
    cursor: pointer;
    flex: 1;
    min-width: 110px;
  }
  body.light select, body.light .btn-small { background: #fff; color: #111; border-color: #ccc; }
  .sphere {
    width: 44px; height: 44px; border-radius: 50%;
    background: radial-gradient(circle at 35% 30%, #c084fc, #6366f1, #1e1b4b);
    box-shadow: 0 0 40px #a855f7;
    animation: float 4s ease-in-out infinite;
    margin: 0 auto 4px;
  }
  @keyframes float {
    0%,100% { transform: translateY(0); }
    50% { transform: translateY(-6px); }
  }
  h1 { font-size: 17px; text-align: center; margin-bottom: 2px; }
  .device { font-size: 11px; color: #8b8b9e; margin-bottom: 6px; text-align:center; }
  .chat {
    width: 100%; max-width: 700px;
    flex: 1;
    overflow-y: auto;
    display: flex; flex-direction: column; gap: 8px;
    padding: 6px;
    min-height: 0;
  }
  .msg { padding: 9px 12px; border-radius: 14px; max-width: 92%; font-size: 14px; line-height: 1.4; word-wrap: break-word; white-space: pre-wrap; }
  .user { align-self: flex-end; background: #a855f7; color:#fff; }
  .ai { align-self: flex-start; background: #1e1530; }
  body.light .ai { background: #fff; color: #111; border: 1px solid #ddd; }
  .meta { font-size: 10px; color: #8b8b9e; margin-top: 6px; }
  .input-box {
    width: 100%; max-width: 700px;
    display: flex; gap: 6px;
    position: sticky;
    bottom: 0;
    background: #0b0713;
    padding: 8px 0 calc(8px + env(safe-area-inset-bottom));
    margin-top: 4px;
  }
  body.light .input-box { background: #f5f5f7; }
  input[type="text"], input[type="email"], input[type="password"] {
    flex: 1;
    padding: 12px;
    border-radius: 12px;
    border: none;
    background: #1a1328;
    color: #fff;
    font-size: 14px;
    outline: none;
    min-width: 0;
  }
  body.light input { background: #fff; color: #111; border: 1px solid #ccc; }
  button.send {
    background: #a855f7;
    border: none;
    color: #fff;
    padding: 0 14px;
    border-radius: 12px;
    font-size: 18px;
    cursor: pointer;
  }
  .attach {
    background: #1a1328;
    border: 1px solid #2a1f3d;
    color: #fff;
    padding: 10px;
    border-radius: 12px;
    cursor: pointer;
    font-size: 16px;
  }
  body.light .attach { background: #fff; color: #111; border-color: #ccc; }
  #preview { max-width: 100px; border-radius: 10px; margin-top: 6px; display:none; }

  /* Экран входа */
  #auth {
    position: fixed;
    inset: 0;
    background: #0b0713;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 12px;
    z-index: 100;
    padding: 20px;
  }
  body.light #auth { background: #f5f5f7; color: #111; }
  #auth h2 { font-size: 22px; }
  #auth input { width: 280px; }
  #auth button {
    width: 280px;
    padding: 12px;
    border-radius: 12px;
    border: none;
    background: #a855f7;
    color: #fff;
    font-weight: bold;
    cursor: pointer;
  }
  .auth-link { color: #a855f7; cursor: pointer; font-size: 13px; }

  @media (max-width: 700px) {
    .sidebar { position: fixed; top:0; left:0; bottom:0; transform: translateX(-100%); box-shadow: 4px 0 30px rgba(0,0,0,0.6); }
    .sidebar.open { transform: translateX(0); }
    .menu-btn { display: block; }
    .chat { padding: 4px; }
    .msg { font-size: 13px; max-width: 95%; }
  }
</style>
</head>
<body>

  <!-- Экран входа -->
  <div id="auth">
    <div class="sphere"></div>
    <h2>Omni AI</h2>
    <input id="authEmail" type="email" placeholder="Email">
    <input id="authPass" type="password" placeholder="Пароль">
    <button onclick="doLogin()">Войти</button>
    <button onclick="doRegister()" style="background:#6366f1;">Регистрация</button>
    <div class="auth-link" onclick="toggleAuth()">Нет аккаунта? Зарегистрироваться</div>
  </div>

  <div class="sidebar" id="sidebar">
    <button onclick="newChat()">+ Новый чат</button>
    <div id="chatList"></div>
    <button onclick="doLogout()" style="background:#444; margin-top:auto;">Выйти</button>
  </div>

  <div class="main" id="mainArea">
    <div class="header">
      <button class="menu-btn" onclick="toggleSidebar(event)">☰</button>
    </div>

    <div class="top-bar">
      <select id="mode">
        <option value="eco">Эко (DeepSeek / фото → Gemini)</option>
        <option value="normal">Обычный (3 ИИ + судья)</option>
      </select>
      <select id="reason">
        <option value="normal">Обычный ответ</option>
        <option value="reason">Рассуждение</option>
      </select>
      <select id="role">
        <option value="Обычный чат">Обычный чат</option>
        <option value="Учитель">Учитель (школа)</option>
        <option value="Проверь меня">Проверь меня</option>
      </select>
      <button class="btn-small" onclick="toggleTheme()">Тема</button>
      <button class="btn-small" onclick="exportChat()">Экспорт</button>
    </div>

    <div class="sphere"></div>
    <h1>Omni AI</h1>
    <div class="device" id="device"></div>

    <div class="chat" id="chat"></div>

    <div class="input-box">
      <label class="attach" for="file">📎</label>
      <input type="file" id="file" accept="image/*" style="display:none">
      <input type="text" id="input" placeholder="Ask anything...">
      <button class="send" onclick="send()">↑</button>
    </div>
    <img id="preview">
  </div>

<script>
  const API = '';
  let token = localStorage.getItem('omni_token') || null;
  let currentChat = null;
  let imageBase64 = null;

  const deviceEl = document.getElementById('device');
  const ua = navigator.userAgent;
  let deviceLabel = '🌐 Браузер';
  if (/Android/i.test(ua)) deviceLabel = '📱 Android';
  else if (/iPhone|iPad|iPod/i.test(ua)) deviceLabel = '📱 iOS';
  else if (/Windows/i.test(ua)) deviceLabel = '💻 Windows';

  if (localStorage.getItem('omni_theme') === 'light') document.body.classList.add('light');

  function toggleTheme() {
    document.body.classList.toggle('light');
    localStorage.setItem('omni_theme', document.body.classList.contains('light') ? 'light' : 'dark');
  }

  function toggleAuth() {
    document.getElementById('auth').style.display = 'flex';
  }

  async function authReq(url, body) {
    const res = await fetch(API + url, {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify(body)
    });
    return res.json();
  }

  async function doLogin() {
    const email = document.getElementById('authEmail').value;
    const password = document.getElementById('authPass').value;
    const data = await authReq('/login', {email, password});
    if (data.token) {
      token = data.token;
      localStorage.setItem('omni_token', token);
      document.getElementById('auth').style.display = 'none';
      loadChats(); loadBalance();
    } else alert(data.error || 'Ошибка');
  }

  async function doRegister() {
    const email = document.getElementById('authEmail').value;
    const password = document.getElementById('authPass').value;
    const data = await authReq('/register', {email, password});
    if (data.token) {
      token = data.token;
      localStorage.setItem('omni_token', token);
      document.getElementById('auth').style.display = 'none';
      loadChats(); loadBalance();
    } else alert(data.error || 'Ошибка');
  }

  function doLogout() {
    localStorage.removeItem('omni_token');
    token = null;
    document.getElementById('auth').style.display = 'flex';
  }

  function toggleSidebar(e) {
    if (e) e.stopPropagation();
    document.getElementById('sidebar').classList.toggle('open');
  }

  document.getElementById('mainArea').addEventListener('click', () => {
    document.getElementById('sidebar').classList.remove('open');
  });

  async function loadBalance() {
    if (!token) return;
    try {
      const res = await fetch(API + '/balance', {headers: {'Authorization': 'Bearer ' + token}});
      const data = await res.json();
      deviceEl.textContent = deviceLabel + ' | Осталось: ' + data.remaining + ' токенов';
    } catch (e) {}
  }

  async function loadChats() {
    if (!token) return;
    const res = await fetch(API + '/chats', {headers: {'Authorization': 'Bearer ' + token}});
    const chats = await res.json();
    const list = document.getElementById('chatList');
    list.innerHTML = '';
    chats.forEach(c => {
      const div = document.createElement('div');
      div.className = 'chat-item';
      div.textContent = c.title || ('Чат ' + c.id);
      div.onclick = (ev) => {
        ev.stopPropagation();
        loadChat(c.id);
        document.getElementById('sidebar').classList.remove('open');
      };
      list.appendChild(div);
    });
    if (chats.length && !currentChat) loadChat(chats[0].id);
  }

  async function loadChat(id) {
    currentChat = id;
    const res = await fetch(API + '/chats/' + id);
    const msgs = await res.json();
    const chat = document.getElementById('chat');
    chat.innerHTML = '';
    msgs.forEach(m => {
      const div = document.createElement('div');
      div.className = 'msg ' + (m.role === 'user' ? 'user' : 'ai');
      div.textContent = m.content;
      chat.appendChild(div);
    });
    chat.scrollTop = chat.scrollHeight;
  }

  async function newChat() {
    const res = await fetch(API + '/chats', {method: 'POST', headers: {'Authorization': 'Bearer ' + token}});
    const data = await res.json();
    await loadChats();
    loadChat(data.id);
    document.getElementById('sidebar').classList.remove('open');
  }

  document.getElementById('file').addEventListener('change', (e) => {
    const file = e.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      imageBase64 = reader.result.split(',')[1];
      const preview = document.getElementById('preview');
      preview.src = reader.result;
      preview.style.display = 'block';
    };
    reader.readAsDataURL(file);
  });

  function exportChat() {
    const chat = document.getElementById('chat');
    let text = '';
    chat.querySelectorAll('.msg').forEach(m => text += m.textContent + '\n\n');
    const blob = new Blob([text], {type: 'text/plain'});
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = 'omni_chat.txt';
    a.click();
  }

  async function send() {
    if (!token) { toggleAuth(); return; }
    const input = document.getElementById('input');
    const chat = document.getElementById('chat');
    const text = input.value.trim();
    if (!text && !imageBase64) return;
    input.value = '';

    const userMsg = document.createElement('div');
    userMsg.className = 'msg user';
    userMsg.textContent = text || '[Фото]';
    chat.appendChild(userMsg);

    const aiMsg = document.createElement('div');
    aiMsg.className = 'msg ai';
    aiMsg.textContent = '⏳ Думаю...';
    chat.appendChild(aiMsg);
    chat.scrollTop = chat.scrollHeight;

    try {
      const res = await fetch(API + '/chat', {
        method: 'POST',
        headers: {'Content-Type': 'application/json', 'Authorization': 'Bearer ' + token},
        body: JSON.stringify({
          message: text,
          mode: document.getElementById('mode').value,
          reason: document.getElementById('reason').value,
          role: document.getElementById('role').value,
          image: imageBase64,
          chat_id: currentChat
        })
      });
      const data = await res.json();
      aiMsg.textContent = data.reply;
      const meta = document.createElement('div');
      meta.className = 'meta';
      if (data.remaining !== undefined) {
        meta.textContent = `≈ ${data.tokens} токенов ≈ $${data.cost} | Осталось: ${data.remaining} токенов`;
      }
      aiMsg.appendChild(meta);
      loadBalance();
      loadChats();
    } catch (e) {
      aiMsg.textContent = 'Ошибка: сервер не отвечает.';
    }
    imageBase64 = null;
    document.getElementById('preview').style.display = 'none';
    chat.scrollTop = chat.scrollHeight;
  }

  document.getElementById('input').addEventListener('keydown', (e) => {
    if (e.key === 'Enter') send();
  });

  if (!token) {
    document.getElementById('auth').style.display = 'flex';
  } else {
    document.getElementById('auth').style.display = 'none';
    loadChats(); loadBalance();
  }
</script>
</body>
</html>
