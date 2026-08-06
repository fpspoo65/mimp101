import http.server
import socketserver
import os
import json
import urllib.parse

PORT = int(os.environ.get("PORT", 8080))
DB_FILE = "database.json"

# ฟังก์ชันสำหรับโหลดฐานข้อมูลผู้ใช้
def load_database():
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return []
    return []

# ฟังก์ชันสำหรับบันทึกฐานข้อมูลผู้ใช้
def save_database(users):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False, indent=4)

# ==================== 1. INDEX.HTML ====================
index_content = """<!DOCTYPE html>
<html lang="th">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ZENOPHONE × RX Script - Chou Kaguya-hime Portal</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Prompt:wght@300;400;500;600;700;800&display=swap');
        * { box-sizing: border-box; }
        body { font-family: 'Prompt', sans-serif; }
        .neon-glow-card { box-shadow: 0 0 40px rgba(236, 72, 153, 0.5), 0 0 20px rgba(168, 85, 247, 0.4), inset 0 0 20px rgba(236, 72, 153, 0.2); }
        .neon-glow-btn { box-shadow: 0 0 30px rgba(236, 72, 153, 0.9), 0 0 15px rgba(168, 85, 247, 0.7); }
        .neon-text { text-shadow: 0 0 15px rgba(236, 72, 153, 0.9), 0 0 30px rgba(168, 85, 247, 0.7); }
        .glass-panel { background: rgba(10, 5, 22, 0.88); backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px); border: 1px solid rgba(236, 72, 153, 0.4); }
        body {
            background-image: url('https://static.zerochan.net/Chou.Kaguya-hime.full.4658215.jpg');
            background-size: cover; background-position: center; background-repeat: no-repeat; background-attachment: fixed;
        }
        @media (max-width: 767px) {
            body { background-image: url('https://static.zerochan.net/Chou.Kaguya-hime.full.4655768.jpg'); }
        }
    </style>
</head>
<body class="text-white min-h-screen flex items-center justify-center p-4 relative overflow-x-hidden">
    <div id="main-card-container" class="relative z-10 w-full max-w-md p-6 md:p-8 rounded-3xl glass-panel neon-glow-card">
        <div id="form-register" class="block">
            <div class="text-center mb-5">
                <h1 class="text-2xl md:text-3xl font-extrabold neon-text">สร้างบัญชีผู้ใช้ใหม่</h1>
                <p class="text-gray-300 text-xs mt-1">สมัครสมาชิกพอร์ทัลสะสมแต้ม</p>
            </div>
            <div class="flex flex-col items-center mb-5">
                <div class="relative w-20 h-20 rounded-full overflow-hidden border-2 border-pink-500/80 bg-black/50 mb-2">
                    <img id="profile-preview" src="" class="w-full h-full object-cover" alt="Profile Preview">
                </div>
            </div>
            <form onsubmit="handleRegister(event)" class="space-y-3.5">
                <div>
                    <label class="block text-xs font-semibold text-pink-300 mb-1">ชื่อผู้ใช้งาน (USERNAME)</label>
                    <input id="reg-username" type="text" required placeholder="Kaguya_Gamer" class="w-full bg-[#150a28]/90 border border-pink-500/40 rounded-xl px-4 py-2.5 text-sm text-white focus:outline-none focus:border-pink-400">
                </div>
                <div>
                    <label class="block text-xs font-semibold text-pink-300 mb-1">อีเมล (EMAIL)</label>
                    <input id="reg-email" type="email" required placeholder="user@domain.com" class="w-full bg-[#150a28]/90 border border-pink-500/40 rounded-xl px-4 py-2.5 text-sm text-white focus:outline-none focus:border-pink-400">
                </div>
                <div>
                    <label class="block text-xs font-semibold text-pink-300 mb-1">รหัสผ่าน (PASSWORD)</label>
                    <input id="reg-password" type="password" required placeholder="••••••••" class="w-full bg-[#150a28]/90 border border-pink-500/40 rounded-xl px-4 py-2.5 text-sm text-white focus:outline-none focus:border-pink-400">
                </div>
                <button type="submit" class="w-full bg-gradient-to-r from-pink-600 to-purple-600 text-white font-bold py-3 rounded-xl text-sm neon-glow-btn">✨ สมัครสมาชิก</button>
                <button type="button" onclick="switchForm('login')" class="w-full bg-white/10 text-gray-200 py-2 rounded-xl text-xs">🔑 ไปหน้าเข้าสู่ระบบ</button>
            </form>
        </div>

        <div id="form-login" class="hidden">
            <div class="text-center mb-6">
                <h1 class="text-2xl md:text-3xl font-extrabold neon-text">เข้าสู่ระบบพอร์ทัล</h1>
            </div>
            <form onsubmit="handleLoginSubmit(event)" class="space-y-4">
                <div>
                    <label class="block text-xs font-semibold text-pink-300 mb-1">อีเมล (EMAIL)</label>
                    <input id="login-email" type="email" required class="w-full bg-[#150a28]/90 border border-pink-500/40 rounded-xl px-4 py-3 text-sm text-white">
                </div>
                <div>
                    <label class="block text-xs font-semibold text-pink-300 mb-1">รหัสผ่าน (PASSWORD)</label>
                    <input id="login-password" type="password" required class="w-full bg-[#150a28]/90 border border-pink-500/40 rounded-xl px-4 py-3 text-sm text-white">
                </div>
                <button type="submit" class="w-full bg-gradient-to-r from-pink-600 to-purple-600 text-white font-bold py-3.5 rounded-xl text-sm neon-glow-btn">🌙 เข้าสู่ระบบ</button>
                <button type="button" onclick="switchForm('register')" class="w-full bg-white/10 text-gray-200 py-2 rounded-xl text-xs">📝 สมัครสมาชิก</button>
            </form>
        </div>
    </div>

    <!-- โหลดเข้าสู่ระบบ -->
    <div id="success-overlay" class="fixed inset-0 z-50 bg-black flex flex-col items-center justify-center hidden opacity-0 transition-opacity duration-700">
        <img src="https://static.zerochan.net/Chou.Kaguya-hime.full.4658215.jpg" class="absolute inset-0 w-full h-full object-cover hidden md:block" alt="Desktop">
        <img src="https://static.zerochan.net/Chou.Kaguya-hime.full.4655768.jpg" class="absolute inset-0 w-full h-full object-cover block md:hidden" alt="Mobile">
        <div class="absolute inset-0 bg-black/70"></div>
        <div class="absolute top-10 z-20 text-center px-4">
            <h2 id="welcome-user-text" class="text-2xl font-extrabold neon-text">ยินดีต้อนรับ</h2>
            <p class="text-xs text-pink-300 mt-2">กำลังโหลดเข้าสู่หน้าหลัก (<span id="countdown-timer">3</span> วินาที)...</p>
        </div>
    </div>

    <script>
        const defaultAvatar = 'https://s1.zerochan.net/Chou.Kaguya-hime.600.4652963.jpg';
        document.getElementById('profile-preview').src = defaultAvatar;

        function switchForm(type) {
            if (type === 'login') {
                document.getElementById('form-register').classList.add('hidden');
                document.getElementById('form-login').classList.remove('hidden');
            } else {
                document.getElementById('form-login').classList.add('hidden');
                document.getElementById('form-register').classList.remove('hidden');
            }
        }

        async function handleRegister(e) {
            e.preventDefault();
            const username = document.getElementById('reg-username').value;
            const email = document.getElementById('reg-email').value;
            const pass = document.getElementById('reg-password').value;
            
            const response = await fetch('/api/register', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ username, email, pass, avatar: defaultAvatar })
            });
            const result = await response.json();
            if(!result.success) {
                alert('⚠️ ' + result.message);
                return;
            }
            localStorage.setItem('current_logged_user', JSON.stringify(result.user));
            triggerSuccess(result.user.username);
        }

        async function handleLoginSubmit(e) {
            e.preventDefault();
            const email = document.getElementById('login-email').value;
            const pass = document.getElementById('login-password').value;
            
            const response = await fetch('/api/login', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ email, pass })
            });
            const result = await response.json();
            if(!result.success) {
                alert('⚠️ ' + result.message);
                return;
            }
            localStorage.setItem('current_logged_user', JSON.stringify(result.user));
            triggerSuccess(result.user.username);
        }

        function triggerSuccess(name) {
            document.getElementById('main-card-container').style.display = 'none';
            const overlay = document.getElementById('success-overlay');
            overlay.classList.remove('hidden');
            setTimeout(() => overlay.classList.remove('opacity-0'), 50);
            document.getElementById('welcome-user-text').innerText = `ยินดีต้อนรับ, @${name}!`;
            let timeLeft = 3;
            const timer = setInterval(() => {
                timeLeft--;
                document.getElementById('countdown-timer').innerText = timeLeft;
                if (timeLeft <= 0) clearInterval(timer);
            }, 1000);
            setTimeout(() => { window.location.href = '/main.html'; }, 3000);
        }
    </script>
</body>
</html>
"""

# ==================== 2. MAIN.HTML ====================
main_content = """<!DOCTYPE html>
<html lang="th">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ZENOPHONE × RX Script - แดชบอร์ดหลัก</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Prompt:wght@300;400;500;600;700;800&display=swap');
        * { box-sizing: border-box; }
        body { font-family: 'Prompt', sans-serif; }
        .neon-glow-card { box-shadow: 0 0 35px rgba(236, 72, 153, 0.4), 0 0 15px rgba(168, 85, 247, 0.3); }
        .neon-glow-btn { box-shadow: 0 0 25px rgba(236, 72, 153, 0.8); }
        .neon-text { text-shadow: 0 0 12px rgba(236, 72, 153, 0.9); }
        .glass-panel { background: rgba(10, 5, 22, 0.90); backdrop-filter: blur(20px); border: 1px solid rgba(236, 72, 153, 0.4); }
        body {
            background-image: url('https://static.zerochan.net/Chou.Kaguya-hime.full.4658215.jpg');
            background-size: cover; background-position: center; background-repeat: no-repeat; background-attachment: fixed;
        }
    </style>
</head>
<body class="text-white min-h-screen flex flex-col justify-between p-3 md:p-6 relative">
    <div class="relative z-10 w-full max-w-7xl mx-auto flex flex-col lg:flex-row gap-6">
        <!-- SIDEBAR -->
        <aside class="w-full lg:w-80 flex flex-col gap-4">
            <div class="glass-panel p-4 rounded-3xl neon-glow-card flex flex-col items-center text-center">
                <div class="relative w-20 h-20 rounded-2xl overflow-hidden border-2 border-pink-400 bg-black mb-3">
                    <img id="profile-avatar" src="" class="w-full h-full object-cover" alt="Avatar">
                </div>
                <h2 id="profile-username" class="font-extrabold text-lg neon-text">@Username</h2>
                <span class="text-[11px] text-pink-300 bg-pink-500/20 px-3 py-0.5 rounded-full uppercase mt-1 mb-3">ZENOPHONE VIP</span>
                <div class="grid grid-cols-2 gap-2 w-full pt-3 border-t border-pink-500/30 text-center">
                    <div class="bg-black/40 p-2 rounded-xl">
                        <div class="text-[10px] text-gray-400">แต้มสะสม</div>
                        <div id="profile-score" class="text-base font-bold text-pink-300">0 PTS</div>
                    </div>
                    <div class="bg-black/40 p-2 rounded-xl">
                        <div class="text-[10px] text-gray-400">เวลาใช้งาน</div>
                        <div id="profile-playtime" class="text-base font-bold text-purple-300">0 นาที</div>
                    </div>
                </div>
            </div>
            <nav class="glass-panel p-3 rounded-3xl neon-glow-card flex flex-col space-y-2">
                <button onclick="logout()" class="w-full bg-red-500/20 text-red-300 py-2.5 rounded-2xl text-xs font-semibold transition hover:bg-red-500/40">🚪 ออกจากระบบ</button>
            </nav>
        </aside>

        <!-- MAIN -->
        <main class="flex-grow">
            <div class="glass-panel p-6 md:p-8 rounded-3xl neon-glow-card space-y-4">
                <h1 class="text-2xl md:text-4xl font-extrabold neon-text">ยินดีต้อนรับสู่แดชบอร์ดหลัก</h1>
                <p class="text-gray-300 text-sm">ระบบเชื่อมต่อฐานข้อมูลเซิร์ฟเวอร์เรียบร้อยแล้ว ข้อมูลสมาชิกและแต้มจะไม่สูญหาย</p>
                <button onclick="addScore(10)" class="bg-gradient-to-r from-pink-600 to-purple-600 px-5 py-2.5 rounded-xl font-bold text-sm neon-glow-btn">🎁 กดรับ +10 แต้มทดสอบ</button>
            </div>
        </main>
    </div>

    <script>
        let currentUser = JSON.parse(localStorage.getItem('current_logged_user'));
        if(!currentUser) {
            window.location.href = '/';
        } else {
            document.getElementById('profile-username').innerText = '@' + currentUser.username;
            document.getElementById('profile-avatar').src = currentUser.avatar || 'https://s1.zerochan.net/Chou.Kaguya-hime.600.4652963.jpg';
            document.getElementById('profile-score').innerText = currentUser.score + ' PTS';
        }

        async function addScore(points) {
            currentUser.score += points;
            document.getElementById('profile-score').innerText = currentUser.score + ' PTS';
            
            // อัปเดตข้อมูลกลับไปเก็บลงเซิร์ฟเวอร์
            await fetch('/api/update', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(currentUser)
            });
            localStorage.setItem('current_logged_user', JSON.stringify(currentUser));
            alert('✨ เพิ่มแต้มสำเร็จ!');
        }

        function logout() {
            localStorage.removeItem('current_logged_user');
            window.location.href = '/';
        }
    </script>
</body>
</html>
"""

# ==================== SERVER HANDLER ====================
class MyHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/' or self.path == '/index.html':
            self.send_response(200)
            self.send_header("Content-type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(index_content.encode('utf-8'))
        elif self.path == '/main.html':
            self.send_response(200)
            self.send_header("Content-type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(main_content.encode('utf-8'))
        else:
            super().do_GET()

    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)
        try:
            data = json.loads(post_data.decode('utf-8'))
        except:
            data = {}

        users = load_database()

        if self.path == '/api/register':
            email = data.get('email')
            if any(u.get('email') == email for u in users):
                response = {"success": False, "message": "อีเมลนี้ถูกใช้งานแล้ว"}
            else:
                new_user = {
                    "username": data.get('username'),
                    "email": email,
                    "pass": data.get('pass'),
                    "avatar": data.get('avatar'),
                    "score": 0,
                    "playtime": 0
                }
                users.append(new_user)
                save_database(users)
                response = {"success": True, "user": new_user}
            
            self.send_response(200)
            self.send_header("Content-type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps(response, ensure_ascii=False).encode('utf-8'))

        elif self.path == '/api/login':
            email = data.get('email')
            password = data.get('pass')
            found_user = None
            for u in users:
                if u.get('email') == email and u.get('pass') == password:
                    found_user = u
                    break
            
            if found_user:
                response = {"success": True, "user": found_user}
            else:
                response = {"success": False, "message": "อีเมลหรือรหัสผ่านไม่ถูกต้อง"}

            self.send_response(200)
            self.send_header("Content-type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps(response, ensure_ascii=False).encode('utf-8'))

        elif self.path == '/api/update':
            email = data.get('email')
            for i, u in enumerate(users):
                if u.get('email') == email:
                    users[i] = data
                    save_database(users)
                    break
            response = {"success": True}
            self.send_response(200)
            self.send_header("Content-type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps(response).encode('utf-8'))

# รันเซิร์ฟเวอร์
if __name__ == "__main__":
    with socketserver.TCPServer(("", PORT), MyHandler) as httpd:
        print(f"Server serving at port {PORT}")
        httpd.serve_forever()
