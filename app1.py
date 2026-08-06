import http.server
import socketserver
import os

PORT = 8080
Directory = "."

# ==================== 1. INDEX.HTML (หน้าสมัคร/เข้าสู่ระบบ + ดาวตกเปลี่ยนสี) ====================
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
            background-image: url('https://static.zerochan.net/Chou.Kaguya-hime.full.4654124.jpg');
            background-size: cover; background-position: center; background-repeat: no-repeat; background-attachment: fixed;
        }
        @media (min-width: 768px) {
            body { background-image: url('https://static.zerochan.net/Chou.Kaguya-hime.full.4656341.jpg'); }
        }
        @keyframes float { 0%, 100% { transform: translateY(0px); } 50% { transform: translateY(-6px); } }
        .float-anim { animation: float 5s ease-in-out infinite; }

        /* ระบบแสงดาวตกเปลี่ยนสีตลอดเวลา */
        .shooting-star {
            position: absolute;
            height: 2px;
            background: linear-gradient(90deg, rgba(255,255,255,1), rgba(236,72,153,0));
            border-radius: 9999px;
            filter: drop-shadow(0 0 6px currentColor);
            animation: fall linear infinite, glowColor linear infinite;
            z-index: 1;
            pointer-events: none;
        }
        @keyframes fall {
            0% { transform: translate(0, 0) rotate(215deg); opacity: 1; }
            100% { transform: translate(-800px, 800px) rotate(215deg); opacity: 0; }
        }
        @keyframes glowColor {
            0% { color: #ec4899; } /* ชมพู */
            33% { color: #a855f7; } /* ม่วง */
            66% { color: #3b82f6; } /* ฟ้า */
            100% { color: #ec4899; }
        }
    </style>
</head>
<body class="text-white min-h-screen flex items-center justify-center p-4 relative overflow-x-hidden">

    <!-- Canvas / ดาวตกพื้นหลัง -->
    <div id="stars-container" class="absolute inset-0 overflow-hidden pointer-events-none z-1"></div>

    <div class="absolute inset-0 bg-gradient-to-t from-[#090514] via-[#090514]/75 to-black/50 z-2"></div>
    <div class="absolute inset-0 bg-[radial-gradient(ellipse_at_center,_var(--tw-gradient-stops))] from-pink-900/15 via-transparent to-black/90 z-2 pointer-events-none"></div>

    <!-- Main Container -->
    <div id="main-card-container" class="relative z-10 w-full max-w-md p-6 md:p-8 rounded-3xl glass-panel neon-glow-card float-anim transition-all duration-300">
        
        <!-- Registration Form -->
        <div id="form-register" class="block">
            <div class="text-center mb-5">
                <div class="inline-flex items-center space-x-2 bg-pink-500/20 text-pink-300 border border-pink-500/50 text-[10px] md:text-xs px-3.5 py-1 rounded-full uppercase tracking-widest mb-2 backdrop-blur-md">
                    <span class="w-2 h-2 rounded-full bg-pink-400 animate-pulse"></span>
                    <span>ZENOPHONE × RX Script Collab</span>
                </div>
                <h1 class="text-2xl md:text-3xl font-extrabold neon-text tracking-wider mt-1">สร้างบัญชีผู้ใช้ใหม่</h1>
                <p class="text-gray-300 text-xs mt-1 font-light">สมัครสมาชิกพอร์ทัลสะสมแต้ม • ธีม <span class="text-pink-400 font-semibold">Chou Kaguya-hime</span></p>
            </div>

            <div class="flex flex-col items-center mb-5">
                <div class="relative w-20 h-20 rounded-full overflow-hidden border-2 border-pink-500/80 neon-glow-btn bg-black/50 mb-2">
                    <img id="profile-preview" src="" class="w-full h-full object-cover" alt="Profile Preview">
                </div>
                <label class="cursor-pointer bg-purple-950/80 hover:bg-purple-900 text-pink-300 border border-pink-500/40 text-xs px-3.5 py-1.5 rounded-full transition shadow-md">
                    📁 อัปโหลดรูปโปรไฟล์จากเครื่อง
                    <input type="file" id="profile-upload" accept="image/*" class="hidden" onchange="handleImageUpload(event)">
                </label>
            </div>

            <form onsubmit="handleRegister(event)" class="space-y-3.5">
                <div>
                    <label class="block text-xs font-semibold text-pink-300 mb-1 uppercase tracking-wider">ชื่อผู้ใช้งาน (USERNAME)</label>
                    <input id="reg-username" type="text" required placeholder="Kaguya_Gamer" class="w-full bg-[#150a28]/90 border border-pink-500/40 rounded-xl px-4 py-2.5 text-sm text-white placeholder-gray-500 focus:outline-none focus:border-pink-400 transition">
                </div>
                <div>
                    <label class="block text-xs font-semibold text-pink-300 mb-1 uppercase tracking-wider">อีเมล (EMAIL)</label>
                    <input id="reg-email" type="email" required placeholder="user@domain.com" class="w-full bg-[#150a28]/90 border border-pink-500/40 rounded-xl px-4 py-2.5 text-sm text-white placeholder-gray-500 focus:outline-none focus:border-pink-400 transition">
                </div>
                <div>
                    <label class="block text-xs font-semibold text-pink-300 mb-1 uppercase tracking-wider">รหัสผ่าน (PASSWORD)</label>
                    <input id="reg-password" type="password" required placeholder="••••••••••••" class="w-full bg-[#150a28]/90 border border-pink-500/40 rounded-xl px-4 py-2.5 text-sm text-white placeholder-gray-500 focus:outline-none focus:border-pink-400 transition">
                </div>
                <div>
                    <label class="block text-xs font-semibold text-pink-300 mb-1 uppercase tracking-wider">ยืนยันรหัสผ่าน (CONFIRM PASSWORD)</label>
                    <input id="reg-conf-password" type="password" required placeholder="••••••••••••" class="w-full bg-[#150a28]/90 border border-pink-500/40 rounded-xl px-4 py-2.5 text-sm text-white placeholder-gray-500 focus:outline-none focus:border-pink-400 transition">
                </div>
                <div class="pt-2 space-y-2">
                    <button type="submit" class="w-full bg-gradient-to-r from-pink-600 via-purple-600 to-indigo-600 hover:from-pink-500 text-white font-bold py-3 rounded-xl neon-glow-btn transition tracking-wider text-sm flex items-center justify-center space-x-2">
                        <span>✨ สมัครสมาชิก / ลงทะเบียน</span>
                    </button>
                    <div class="grid grid-cols-2 gap-2">
                        <button type="button" onclick="switchForm('login')" class="bg-white/10 hover:bg-white/20 border border-white/20 text-gray-200 font-semibold py-2 rounded-xl text-xs transition text-center">🔑 เข้าสู่ระบบ</button>
                        <button type="button" onclick="location.reload()" class="bg-red-500/20 hover:bg-red-500/30 border border-red-500/40 text-red-300 font-semibold py-2 rounded-xl text-xs transition text-center">❌ ยกเลิก</button>
                    </div>
                </div>
            </form>
        </div>

        <!-- Login Form -->
        <div id="form-login" class="hidden">
            <div class="text-center mb-6">
                <div class="inline-flex items-center space-x-2 bg-pink-500/20 text-pink-300 border border-pink-500/50 text-[10px] md:text-xs px-3.5 py-1 rounded-full uppercase tracking-widest mb-2 backdrop-blur-md">
                    <span class="w-2 h-2 rounded-full bg-pink-400 animate-pulse"></span>
                    <span>ZENOPHONE × RX Script Collab</span>
                </div>
                <h1 class="text-2xl md:text-3xl font-extrabold neon-text tracking-wider mt-1">เข้าสู่ระบบพอร์ทัล</h1>
                <p class="text-gray-300 text-xs mt-1 font-light">กรอกอีเมลและรหัสผ่านเพื่อเข้าใช้งาน</p>
            </div>

            <form onsubmit="handleLoginSubmit(event)" class="space-y-4">
                <div>
                    <label class="block text-xs font-semibold text-pink-300 mb-1.5 uppercase tracking-wider">อีเมลที่สมัคร (EMAIL)</label>
                    <input id="login-email" type="email" required placeholder="user@domain.com" class="w-full bg-[#150a28]/90 border border-pink-500/40 rounded-xl px-4 py-3 text-sm text-white placeholder-gray-500 focus:outline-none focus:border-pink-400 transition">
                </div>
                <div>
                    <label class="block text-xs font-semibold text-pink-300 mb-1.5 uppercase tracking-wider">รหัสผ่าน (PASSWORD)</label>
                    <input id="login-password" type="password" required placeholder="••••••••••••" class="w-full bg-[#150a28]/90 border border-pink-500/40 rounded-xl px-4 py-3 text-sm text-white placeholder-gray-500 focus:outline-none focus:border-pink-400 transition">
                </div>
                <div class="pt-3 space-y-2">
                    <button type="submit" class="w-full bg-gradient-to-r from-pink-600 via-purple-600 to-indigo-600 hover:from-pink-500 text-white font-bold py-3.5 rounded-xl neon-glow-btn transition tracking-wider text-sm flex items-center justify-center space-x-2">
                        <span>🌙 เข้าสู่ระบบ</span>
                    </button>
                    <div class="grid grid-cols-2 gap-2">
                        <button type="button" onclick="switchForm('register')" class="bg-white/10 hover:bg-white/20 border border-white/20 text-gray-200 font-semibold py-2 rounded-xl text-xs transition text-center">📝 สมัครสมาชิก</button>
                        <button type="button" onclick="location.reload()" class="bg-red-500/20 hover:bg-red-500/30 border border-red-500/40 text-red-300 font-semibold py-2 rounded-xl text-xs transition text-center">❌ ยกเลิก</button>
                    </div>
                </div>
            </form>
        </div>
    </div>

    <!-- Full-Screen GIF Success Overlay -->
    <div id="success-overlay" class="fixed inset-0 z-50 bg-black flex flex-col items-center justify-center hidden opacity-0 transition-opacity duration-700">
        <img id="gif-desktop" src="https://media.giphy.com/media/k9TWXWmKRjmgappydi/giphy.gif" class="absolute inset-0 w-full h-full object-cover hidden md:block" alt="Desktop Giphy GIF">
        <img id="gif-mobile" src="https://media.giphy.com/media/O4dW6bffssa1somUWY/giphy.gif" class="absolute inset-0 w-full h-full object-cover block md:hidden" alt="Mobile Giphy GIF">
        <div class="absolute inset-0 bg-gradient-to-t from-black/80 via-black/30 to-black/60 pointer-events-none"></div>

        <div class="absolute top-6 z-20 text-center px-4 flex flex-col items-center">
            <div id="success-avatar" class="w-16 h-16 rounded-full overflow-hidden border-2 border-pink-400 mb-2 shadow-lg bg-black"></div>
            <span class="bg-pink-500/30 text-pink-200 border border-pink-500/60 text-xs px-4 py-1.5 rounded-full uppercase tracking-widest inline-block mb-1 backdrop-blur-md">✨ เข้าสู่ระบบสำเร็จ!</span>
            <h2 id="welcome-user-text" class="text-xl md:text-3xl font-extrabold neon-text">ยินดีต้อนรับ</h2>
        </div>

        <div class="absolute bottom-10 z-20">
            <a href="main.html" class="bg-pink-600/90 hover:bg-pink-500 text-white font-bold px-8 py-3 rounded-2xl text-sm neon-glow-btn transition transform hover:scale-105 backdrop-blur-md inline-block text-center">
                🚀 ไปยังหน้าหลัก
            </a>
        </div>
    </div>

    <script>
        // สร้างเอฟเฟกต์ดาวตกวิ่งผ่านหน้าจออัตโนมัติ
        function createShootingStar() {
            const container = document.getElementById('stars-container');
            if (!container) return;
            const star = document.createElement('div');
            star.className = 'shooting-star';
            
            const startX = Math.random() * window.innerWidth;
            const startY = Math.random() * (window.innerHeight / 2);
            const duration = Math.random() * 2 + 1.5; // ความเร็ว 1.5 - 3.5 วินาที
            const length = Math.random() * 80 + 70; // ความยาวดาวตก

            star.style.left = startX + 'px';
            star.style.top = startY + 'px';
            star.style.width = length + 'px';
            star.style.animationDuration = duration + 's';

            container.appendChild(star);

            setTimeout(() => {
                star.remove();
            }, duration * 1000);
        }
        setInterval(createShootingStar, 300); // สร้างดาวตกทุกๆ 0.3 วินาที

        const defaultAvatars = [
            'https://s1.zerochan.net/Chou.Kaguya-hime.600.4658914.jpg',
            'https://s1.zerochan.net/Chou.Kaguya-hime.600.4650378.jpg',
            'https://s1.zerochan.net/Chou.Kaguya-hime.600.4656192.jpg'
        ];

        let customImageUploaded = false;
        let selectedAvatarUrl = '';

        function initRandomAvatar() {
            if (!customImageUploaded) {
                const randomIndex = Math.floor(Math.random() * defaultAvatars.length);
                selectedAvatarUrl = defaultAvatars[randomIndex];
                document.getElementById('profile-preview').src = selectedAvatarUrl;
            }
        }

        function handleImageUpload(event) {
            const file = event.target.files[0];
            if (file) {
                const reader = new FileReader();
                reader.onload = function(e) {
                    selectedAvatarUrl = e.target.result;
                    document.getElementById('profile-preview').src = selectedAvatarUrl;
                    customImageUploaded = true;
                }
                reader.readAsDataURL(file);
            }
        }

        window.onload = initRandomAvatar;

        function switchForm(type) {
            const regForm = document.getElementById('form-register');
            const loginForm = document.getElementById('form-login');
            if (type === 'login') {
                regForm.classList.add('hidden');
                loginForm.classList.remove('hidden');
            } else {
                loginForm.classList.add('hidden');
                regForm.classList.remove('hidden');
            }
        }

        function handleRegister(e) {
            e.preventDefault();
            const username = document.getElementById('reg-username').value;
            const email = document.getElementById('reg-email').value;
            const pass = document.getElementById('reg-password').value;
            const confPass = document.getElementById('reg-conf-password').value;

            if (pass !== confPass) {
                alert('⚠️ รหัสผ่านและการยืนยันรหัสผ่านไม่ตรงกัน!');
                return;
            }

            let users = JSON.parse(localStorage.getItem('portal_users')) || [];
            if (users.find(u => u.email === email)) {
                alert('⚠️ อีเมลนี้สมัครสมาชิกไปแล้ว!');
                return;
            }

            const newUser = { username, email, pass, avatar: selectedAvatarUrl };
            users.push(newUser);
            localStorage.setItem('portal_users', JSON.stringify(users));
            localStorage.setItem('current_logged_user', JSON.stringify(newUser));

            alert('✨ สมัครสมาชิกสำเร็จ! กำลังพาเข้าสู่ระบบ...');
            triggerSuccess(newUser.username, newUser.avatar);
        }

        function handleLoginSubmit(e) {
            e.preventDefault();
            const email = document.getElementById('login-email').value;
            const pass = document.getElementById('login-password').value;

            let users = JSON.parse(localStorage.getItem('portal_users')) || [];
            const user = users.find(u => u.email === email);

            if (!user) {
                alert('⚠️ ไม่พบอีเมลนี้ในระบบ กรุณาสมัครสมาชิกก่อน!');
                return;
            }
            if (user.pass !== pass) {
                alert('⚠️ รหัสผ่านไม่ถูกต้อง!');
                return;
            }

            localStorage.setItem('current_logged_user', JSON.stringify(user));
            triggerSuccess(user.username, user.avatar);
        }

        function triggerSuccess(name, avatar) {
            const cardContainer = document.getElementById('main-card-container');
            const overlay = document.getElementById('success-overlay');
            const welcomeText = document.getElementById('welcome-user-text');
            const successAvatar = document.getElementById('success-avatar');

            welcomeText.innerText = `ยินดีต้อนรับ, @${name}! ✨`;
            successAvatar.innerHTML = `<img src="${avatar}" class="w-full h-full object-cover">`;

            cardContainer.classList.add('scale-95', 'opacity-0');
            setTimeout(() => {
                cardContainer.style.display = 'none';
                overlay.classList.remove('hidden');
                setTimeout(() => {
                    overlay.classList.remove('opacity-0');
                }, 50);
            }, 300);
        }
    </script>
</body>
</html>
"""

# ==================== 2. MAIN.HTML (หน้าหลัก + ดาวตกเปลี่ยนสี) ====================
main_content = """<!DOCTYPE html>
<html lang="th">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>หน้าหลัก - ZENOPHONE × RX Script Portal</title>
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
            background-image: url('https://static.zerochan.net/Chou.Kaguya-hime.full.4654124.jpg');
            background-size: cover; background-position: center; background-repeat: no-repeat; background-attachment: fixed;
        }
        @media (min-width: 768px) {
            body { background-image: url('https://static.zerochan.net/Chou.Kaguya-hime.full.4656341.jpg'); }
        }

        /* ระบบแสงดาวตกเปลี่ยนสีตลอดเวลา */
        .shooting-star {
            position: absolute;
            height: 2px;
            background: linear-gradient(90deg, rgba(255,255,255,1), rgba(236,72,153,0));
            border-radius: 9999px;
            filter: drop-shadow(0 0 6px currentColor);
            animation: fall linear infinite, glowColor linear infinite;
            z-index: 1;
            pointer-events: none;
        }
        @keyframes fall {
            0% { transform: translate(0, 0) rotate(215deg); opacity: 1; }
            100% { transform: translate(-800px, 800px) rotate(215deg); opacity: 0; }
        }
        @keyframes glowColor {
            0% { color: #ec4899; }
            33% { color: #a855f7; }
            66% { color: #3b82f6; }
            100% { color: #ec4899; }
        }
    </style>
</head>
<body class="text-white min-h-screen flex flex-col items-center justify-between p-4 relative overflow-x-hidden">

    <!-- Canvas / ดาวตกพื้นหลัง -->
    <div id="stars-container" class="absolute inset-0 overflow-hidden pointer-events-none z-1"></div>

    <div class="absolute inset-0 bg-gradient-to-t from-[#090514] via-[#090514]/75 to-black/50 z-2"></div>
    <div class="absolute inset-0 bg-[radial-gradient(ellipse_at_center,_var(--tw-gradient-stops))] from-pink-900/15 via-transparent to-black/90 z-2 pointer-events-none"></div>

    <!-- Header Navbar -->
    <header class="relative z-10 w-full max-w-4xl flex justify-between items-center py-4 px-6 glass-panel rounded-2xl mb-6 neon-glow-card">
        <div class="flex items-center space-x-3">
            <div id="nav-avatar" class="w-10 h-10 rounded-full overflow-hidden border border-pink-400 bg-black"></div>
            <div>
                <h3 id="nav-username" class="font-bold text-sm neon-text">Loading...</h3>
                <span class="text-[10px] text-pink-300 uppercase tracking-widest">สมาชิกพอร์ทัล</span>
            </div>
        </div>
        <button onclick="logout()" class="bg-red-500/20 hover:bg-red-500/40 border border-red-500/50 text-red-300 text-xs px-4 py-2 rounded-xl transition font-semibold">
            🚪 ออกจากระบบ
        </button>
    </header>

    <!-- Main Content Dashboard with Steps -->
    <main class="relative z-10 w-full max-w-4xl flex-grow flex flex-col items-center justify-center text-center px-4 space-y-6">
        
        <!-- STEP 1: หน้าหลักต้อนรับ -->
        <div id="step-1" class="glass-panel p-8 md:p-12 rounded-3xl neon-glow-card w-full max-w-xl block transition-all duration-300">
            <div class="inline-flex items-center space-x-2 bg-pink-500/20 text-pink-300 border border-pink-500/50 text-xs px-4 py-1 rounded-full uppercase tracking-widest mb-4">
                ✨ แดชบอร์ดหลักระบบเสมือน
            </div>
            <h1 class="text-3xl md:text-4xl font-extrabold neon-text mb-3">ยินดีต้อนรับสู่หน้าหลัก</h1>
            <p class="text-gray-300 text-sm font-light mb-6">
                ระบบพอร์ทัลสะสมแต้มและจัดการบริการคลาวด์ ธีม <span class="text-pink-400 font-semibold">Chou Kaguya-hime</span>
            </p>
            
            <div class="bg-black/40 border border-pink-500/30 p-4 rounded-2xl text-left space-y-2 mb-6">
                <p class="text-xs text-pink-300 font-semibold uppercase tracking-wider">ข้อมูลบัญชีของคุณ:</p>
                <p class="text-xs text-gray-300">👤 ชื่อผู้ใช้: <span id="info-username" class="text-white font-bold">-</span></p>
                <p class="text-xs text-gray-300">📧 อีเมล: <span id="info-email" class="text-white font-bold">-</span></p>
            </div>

            <button onclick="nextStep(2)" class="w-full bg-gradient-to-r from-pink-600 via-purple-600 to-indigo-600 hover:from-pink-500 text-white font-bold py-3.5 rounded-xl neon-glow-btn transition tracking-wider text-sm flex items-center justify-center space-x-2">
                <span>ถัดไป ➔</span>
            </button>
        </div>

        <!-- STEP 2: กฎของเว็บไซต์ -->
        <div id="step-2" class="glass-panel p-8 md:p-12 rounded-3xl neon-glow-card w-full max-w-xl hidden transition-all duration-300 text-left">
            <div class="text-center mb-4">
                <span class="bg-pink-500/20 text-pink-300 border border-pink-500/50 text-xs px-4 py-1 rounded-full uppercase tracking-widest">
                    📜 กฎระเบียบและข้อปฏิบัติของเว็บไซต์
                </span>
            </div>
            <h2 class="text-2xl font-extrabold neon-text mb-4 text-center">กฎระเบียบการใช้งาน</h2>
            
            <div class="bg-black/50 border border-pink-500/30 p-4 rounded-2xl space-y-3 text-xs md:text-sm text-gray-200 mb-6 leading-relaxed">
                <p>1. <strong>ห้ามโกงหรือกระทำการใดๆ</strong> ที่ส่งผลกระทบต่อระบบความปลอดภัยของเซิร์ฟเวอร์หรือพอร์ทัลสะสมแต้ม</p>
                <p>2. <strong>ห้ามใส่ร้าย ป้ายสี หรือโพสต์ข้อความโจมตีผู้อื่น</strong> อย่างไม่มีเหตุผลหรือสร้างความเสียหายต่อสมาชิกท่านอื่นภายในชุมชน</p>
                <p>3. การใช้งานทุกฟีเจอร์ต้องอยู่ภายใต้ความสุภาพเรียบร้อย หากฝ่าฝืนทีมงานขอสงวนสิทธิ์ในการระงับบัญชีทันทีโดยไม่ต้องแจ้งให้ทราบล่วงหน้า</p>
            </div>

            <button onclick="nextStep(3)" class="w-full bg-gradient-to-r from-pink-600 via-purple-600 to-indigo-600 hover:from-pink-500 text-white font-bold py-3.5 rounded-xl neon-glow-btn transition tracking-wider text-sm text-center">
                ถัดไป ➔
            </button>
        </div>

        <!-- STEP 3: นโยบายและเงื่อนไขการใช้งาน -->
        <div id="step-3" class="glass-panel p-8 md:p-12 rounded-3xl neon-glow-card w-full max-w-xl hidden transition-all duration-300 text-left">
            <div class="text-center mb-4">
                <span class="bg-pink-500/20 text-pink-300 border border-pink-500/50 text-xs px-4 py-1 rounded-full uppercase tracking-widest">
                    🛡️ นโยบายความเป็นส่วนตัวและเงื่อนไข
                </span>
            </div>
            <h2 class="text-2xl font-extrabold neon-text mb-3 text-center">นโยบายการใช้งานระบบ</h2>
            
            <div class="bg-black/50 border border-pink-500/30 p-4 rounded-2xl space-y-3 text-xs md:text-sm text-gray-300 mb-6 leading-relaxed max-h-48 overflow-y-auto">
                <p>ยินดีต้อนรับสู่แพลตฟอร์ม ZENOPHONE × RX Script Collab นโยบายฉบับนี้อธิบายถึงการเก็บรวบรวม การใช้งาน และการปกป้องข้อมูลส่วนบุคคลของคุณ ข้อมูลทั้งหมดที่ท่านให้ไว้ เช่น ชื่อผู้ใช้ อีเมล และรูปโปรไฟล์ จะถูกจัดเก็บอย่างปลอดภัยผ่านระบบ LocalStorage และระบบเข้ารหัสเบื้องต้นเพื่อใช้ในการยืนยันตัวตนและการสะสมแต้มบริการคลาวด์</p>
                <p>ท่านรับทราบและตกลงว่าทางผู้พัฒนาจะไม่รับผิดชอบต่อความเสียหายใดๆ ที่เกิดจากการใช้งานผิดวิธี หรือการเปิดเผยรหัสผ่านแก่บุคคลอื่น ทั้งนี้เรามุ่งมั่นที่จะพัฒนาเสถียรภาพของระบบอย่างต่อเนื่องเพื่อประโยชน์สูงสุดของผู้ใช้งานทุกท่าน</p>
            </div>

            <!-- Checkbox ติ๊กถูกยอมรับนโยบาย -->
            <div class="flex items-center space-x-3 mb-6 bg-purple-950/40 p-3.5 rounded-xl border border-pink-500/30">
                <input type="checkbox" id="accept-policy" onchange="togglePolicyCheck()" class="w-5 h-5 rounded bg-black border-pink-500 text-pink-600 focus:ring-0 cursor-pointer">
                <label for="accept-policy" class="text-xs md:text-sm text-pink-200 cursor-pointer select-none">
                    ข้าพเจ้าได้อ่านและยอมรับกฎระเบียบรวมถึงนโยบายความเป็นส่วนตัวทั้งหมดแล้ว
                </label>
            </div>

            <!-- ปุ่มไปยังหน้าหลัก (ลิงก์ในอนาคต ถูกปิดการใช้งานจนกว่าจะติ๊กถูก) -->
            <a id="main-link-btn" href="#" onclick="goToMainAppLink(event)" class="w-full bg-gray-600 text-gray-400 font-bold py-3.5 rounded-xl transition tracking-wider text-sm text-center block pointer-events-none opacity-50">
                🚀 ไปยังหน้าหลัก
            </a>
        </div>

    </main>

    <!-- Footer -->
    <footer class="relative z-10 text-center py-4 text-xs text-gray-500">
        ZENOPHONE × RX Script Collab © 2026. All Rights Reserved.
    </footer>

    <script>
        // สร้างเอฟเฟกต์ดาวตกวิ่งผ่านหน้าจออัตโนมัติ
        function createShootingStar() {
            const container = document.getElementById('stars-container');
            if (!container) return;
            const star = document.createElement('div');
            star.className = 'shooting-star';
            
            const startX = Math.random() * window.innerWidth;
            const startY = Math.random() * (window.innerHeight / 2);
            const duration = Math.random() * 2 + 1.5;
            const length = Math.random() * 80 + 70;

            star.style.left = startX + 'px';
            star.style.top = startY + 'px';
            star.style.width = length + 'px';
            star.style.animationDuration = duration + 's';

            container.appendChild(star);

            setTimeout(() => {
                star.remove();
            }, duration * 1000);
        }
        setInterval(createShootingStar, 300);

        window.onload = function() {
            const userData = JSON.parse(localStorage.getItem('current_logged_user'));
            if (!userData) {
                window.location.href = 'index.html';
                return;
            }

            document.getElementById('nav-username').innerText = `@${userData.username}`;
            document.getElementById('info-username').innerText = userData.username;
            document.getElementById('info-email').innerText = userData.email;
            
            if (userData.avatar) {
                document.getElementById('nav-avatar').innerHTML = `<img src="${userData.avatar}" class="w-full h-full object-cover">`;
            }
        }

        function nextStep(stepNumber) {
            document.getElementById('step-1').classList.add('hidden');
            document.getElementById('step-2').classList.add('hidden');
            document.getElementById('step-3').classList.add('hidden');
            document.getElementById(`step-${stepNumber}`).classList.remove('hidden');
        }

        function togglePolicyCheck() {
            const checkbox = document.getElementById('accept-policy');
            const btn = document.getElementById('main-link-btn');

            if (checkbox.checked) {
                btn.classList.remove('bg-gray-600', 'text-gray-400', 'pointer-events-none', 'opacity-50');
                btn.classList.add('bg-gradient-to-r', 'from-pink-600', 'via-purple-600', 'to-indigo-600', 'hover:from-pink-500', 'text-white', 'neon-glow-btn');
            } else {
                btn.classList.add('bg-gray-600', 'text-gray-400', 'pointer-events-none', 'opacity-50');
                btn.classList.remove('bg-gradient-to-r', 'from-pink-600', 'via-purple-600', 'to-indigo-600', 'hover:from-pink-500', 'text-white', 'neon-glow-btn');
            }
        }

        function goToMainAppLink(e) {
            e.preventDefault();
            alert('🚀 ยินดีต้อนรับสู่ระบบหลัก! (เตรียมเชื่อมต่อลิงก์หน้าหลักในอนาคต)');
        }

        function logout() {
            localStorage.removeItem('current_logged_user');
            window.location.href = 'index.html';
        }
    </script>
</body>
</html>
"""

# เขียนไฟล์ index.html และ main.html
with open("index.html", "w", encoding="utf-8") as f:
    f.write(index_content)

with open("main.html", "w", encoding="utf-8") as f:
    f.write(main_content)

class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=Directory, **kwargs)

with socketserver.TCPServer(("", PORT), Handler) as httpd:
    print(f"🚀 เซิร์ฟเวอร์ทำงานแล้ว! เปิดเบราว์เซอร์ไปที่: http://localhost:{PORT}")
    httpd.serve_forever()
