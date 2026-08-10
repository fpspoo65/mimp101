import http.server
import socketserver
import os
import json
import urllib.parse
import urllib.request
import time
import random
import string

PORT = int(os.environ.get("PORT", 8080))
Directory = "."
DB_FILE = "database.json"

# ความจำสำหรับห้องเกม XO และแชทชั่วคราวบน Server
XO_ROOMS = {}

# รายการคำหยาบสำหรับระบบกรองคำพูด
BAD_WORDS = ["1", "2", "3", "ไอสัส", "ควย", "เย็ด", "มึง", "กู", "สัตว์", "เหี้ย", "EIEI_BAD"]

def load_database():
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict) and "users" in data:
                    return data
        except:
            pass
    return {"users": [], "online_ips": {}}

def save_database(data):
    try:
        with open(DB_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
    except Exception as e:
        print(f"Error saving database: {e}")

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
    <div id="vpn-block-screen" class="fixed inset-0 z-50 bg-black/95 flex flex-col items-center justify-center p-6 text-center hidden">
        <div class="glass-panel p-8 rounded-3xl max-w-md w-full border border-red-500/50 space-y-4">
            <div class="text-4xl">🚨</div>
            <h2 class="text-2xl font-extrabold text-red-400">ตรวจพบการใช้งาน VPN / Proxy</h2>
            <p class="text-xs text-gray-300">ระบบรักษาความปลอดภัยไม่อนุญาตให้เข้าใช้งานเว็บไซต์ผ่านเครือข่าย VPN กรุณาปิดการใช้งาน VPN แล้วรีเฟรชหน้าใหม่อีกครั้ง</p>
            <button onclick="location.reload()" class="w-full bg-red-600 hover:bg-red-500 text-white font-bold py-3 rounded-xl text-xs transition">🔄 ตรวจสอบใหม่อีกครั้ง</button>
        </div>
    </div>

    <div id="main-card-container" class="relative z-10 w-full max-w-md p-6 md:p-8 rounded-3xl glass-panel neon-glow-card">
        <!-- ฟอร์มสมัครสมาชิก -->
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

        <!-- ฟอร์มเข้าสู่ระบบ -->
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
                <div class="flex gap-2">
                    <button type="button" onclick="switchForm('register')" class="w-1/2 bg-white/10 text-gray-200 py-2 rounded-xl text-xs">📝 สมัครสมาชิก</button>
                    <button type="button" onclick="switchForm('forgot')" class="w-1/2 bg-pink-500/20 text-pink-300 border border-pink-500/40 py-2 rounded-xl text-xs">🔄 ลืมรหัสผ่าน</button>
                </div>
            </form>
        </div>

        <!-- ฟอร์มกู้คืนรหัสผ่าน -->
        <div id="form-forgot" class="hidden">
            <div class="text-center mb-6">
                <h1 class="text-2xl md:text-3xl font-extrabold neon-text">กู้คืนบัญชี / ตั้งรหัสผ่านใหม่</h1>
                <p class="text-gray-300 text-xs mt-1">กรอกอีเมลที่เคยสมัครไว้เพื่อตั้งรหัสผ่านใหม่</p>
            </div>
            <form onsubmit="handleForgotSubmit(event)" class="space-y-4">
                <div>
                    <label class="block text-xs font-semibold text-pink-300 mb-1">อีเมลที่สมัครไว้ (EMAIL)</label>
                    <input id="forgot-email" type="email" required placeholder="user@domain.com" class="w-full bg-[#150a28]/90 border border-pink-500/40 rounded-xl px-4 py-3 text-sm text-white">
                </div>
                <div>
                    <label class="block text-xs font-semibold text-pink-300 mb-1">รหัสผ่านใหม่ (NEW PASSWORD)</label>
                    <input id="forgot-new-password" type="password" required placeholder="••••••••" class="w-full bg-[#150a28]/90 border border-pink-500/40 rounded-xl px-4 py-3 text-sm text-white">
                </div>
                <div class="flex gap-2 pt-2">
                    <button type="submit" class="w-1/2 bg-gradient-to-r from-pink-600 to-purple-600 text-white font-bold py-3 rounded-xl text-xs neon-glow-btn">✅ ยืนยัน</button>
                    <button type="button" onclick="switchForm('login')" class="w-1/2 bg-white/10 hover:bg-white/20 text-gray-200 font-bold py-3 rounded-xl text-xs transition">❌ ยกเลิก</button>
                </div>
            </form>
        </div>
    </div>

    <!-- MODAL: เลือกภาษาสำหรับสมาชิกใหม่ -->
    <div id="welcome-lang-modal" class="fixed inset-0 z-50 bg-black/90 flex items-center justify-center p-4 hidden">
        <div class="glass-panel p-6 rounded-3xl w-full max-w-sm text-center space-y-4 border border-pink-500/60">
            <div class="text-3xl">🌐</div>
            <h3 class="font-extrabold text-pink-300 text-base">กรุณาเลือกภาษาที่คุณต้องการใช้งาน</h3>
            <p class="text-[11px] text-gray-300">Please select your preferred language / 使用する言語を選択してください</p>
            <div class="space-y-2 pt-2">
                <button onclick="setNewUserLanguage('th')" class="w-full bg-pink-600 hover:bg-pink-500 text-white font-bold py-2.5 rounded-xl text-xs transition">🇹🇭 ภาษาไทย (Thai)</button>
                <button onclick="setNewUserLanguage('en')" class="w-full bg-purple-600 hover:bg-purple-500 text-white font-bold py-2.5 rounded-xl text-xs transition">🇬🇧 English</button>
                <button onclick="setNewUserLanguage('jp')" class="w-full bg-indigo-600 hover:bg-indigo-500 text-white font-bold py-2.5 rounded-xl text-xs transition">🇯🇵 日本語 (Japanese)</button>
            </div>
        </div>
    </div>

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

        async function checkVPN() {
            try {
                let res = await fetch('https://ipapi.co/json/');
                let data = await res.json();
                if (data.org && (data.org.toLowerCase().includes('vpn') || data.org.toLowerCase().includes('proxy') || data.org.toLowerCase().includes('hosting'))) {
                    document.getElementById('vpn-block-screen').classList.remove('hidden');
                }
            } catch (err) {
                console.log("VPN Check skipped");
            }
        }
        checkVPN();

        function switchForm(type) {
            document.getElementById('form-register').classList.add('hidden');
            document.getElementById('form-login').classList.add('hidden');
            document.getElementById('form-forgot').classList.add('hidden');

            if (type === 'login') {
                document.getElementById('form-login').classList.remove('hidden');
            } else if (type === 'register') {
                document.getElementById('form-register').classList.remove('hidden');
            } else if (type === 'forgot') {
                document.getElementById('form-forgot').classList.remove('hidden');
            }
        }

        let pendingRegisteredUser = null;

        async function handleRegister(e) {
            e.preventDefault();
            const username = document.getElementById('reg-username').value.trim();
            const email = document.getElementById('reg-email').value.trim();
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
            pendingRegisteredUser = result.user;
            document.getElementById('welcome-lang-modal').classList.remove('hidden');
        }

        function setNewUserLanguage(lang) {
            if(pendingRegisteredUser) {
                pendingRegisteredUser.language = lang;
                localStorage.setItem('current_logged_user', JSON.stringify(pendingRegisteredUser));
                fetch('/api/update', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(pendingRegisteredUser)
                });
                document.getElementById('welcome-lang-modal').classList.add('hidden');
                triggerSuccess(pendingRegisteredUser.username);
            }
        }

        async function handleLoginSubmit(e) {
            e.preventDefault();
            const email = document.getElementById('login-email').value.trim();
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
            if(!result.user.language) result.user.language = 'th';
            localStorage.setItem('current_logged_user', JSON.stringify(result.user));
            triggerSuccess(result.user.username);
        }

        async function handleForgotSubmit(e) {
            e.preventDefault();
            const email = document.getElementById('forgot-email').value.trim();
            const newPass = document.getElementById('forgot-new-password').value;

            const response = await fetch('/api/forgot-password', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ email, newPass })
            });
            const result = await response.json();
            if(!result.success) {
                alert('⚠️ ' + result.message);
                return;
            }
            alert('🎉 ' + result.message);
            switchForm('login');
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
            setTimeout(() => { window.location.href = 'main.html'; }, 3000);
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
            transition: background-image 0.6s ease-in-out;
        }
        @keyframes rainbow-text {
            0% { color: #ff0000; text-shadow: 0 0 10px #ff0000; }
            16% { color: #ff7f00; text-shadow: 0 0 10px #ff7f00; }
            33% { color: #ffff00; text-shadow: 0 0 10px #ffff00; }
            50% { color: #00ff00; text-shadow: 0 0 10px #00ff00; }
            66% { color: #0000ff; text-shadow: 0 0 10px #0000ff; }
            83% { color: #4b0082; text-shadow: 0 0 10px #4b0082; }
            100% { color: #8b00ff; text-shadow: 0 0 10px #8b00ff; }
        }
        .rainbow-animation {
            animation: rainbow-text 3s infinite;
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
                        <div class="text-[10px] text-gray-400" data-i18n="score_label">แต้มสะสม</div>
                        <div id="profile-score" class="text-base font-bold text-pink-300">0 PTS</div>
                    </div>
                    <div class="bg-black/40 p-2 rounded-xl">
                        <div class="text-[10px] text-gray-400" data-i18n="playtime_label">เวลาเล่น</div>
                        <div id="profile-playtime" class="text-base font-bold text-purple-300">0 นาที</div>
                    </div>
                </div>
            </div>

            <nav class="glass-panel p-3 rounded-3xl neon-glow-card flex flex-col space-y-2">
                <button onclick="switchTab('home')" id="btn-tab-home" class="nav-btn w-full flex items-center space-x-3 px-4 py-3 rounded-2xl text-sm font-semibold transition bg-pink-600/30 border border-pink-500/60 text-pink-200">
                    <span>🏠</span><span data-i18n="menu_home">หน้าหลัก (Dashboard)</span>
                </button>
                <button onclick="switchTab('activities')" id="btn-tab-activities" class="nav-btn w-full flex items-center space-x-3 px-4 py-3 rounded-2xl text-sm font-semibold transition hover:bg-white/10 text-gray-300">
                    <span>🎯</span><span data-i18n="menu_activities">กิจกรรมทั้งหมด</span>
                </button>
                <button onclick="switchTab('xo')" id="btn-tab-xo" class="nav-btn w-full flex items-center space-x-3 px-4 py-3 rounded-2xl text-sm font-semibold transition hover:bg-white/10 text-gray-300">
                    <span>🎮</span><span data-i18n="menu_xo">เกม XO ออนไลน์</span>
                </button>
                <button onclick="switchTab('support')" id="btn-tab-support" class="nav-btn w-full flex items-center space-x-3 px-4 py-3 rounded-2xl text-sm font-semibold transition hover:bg-white/10 text-gray-300">
                    <span>💖</span><span data-i18n="menu_support">สนับสนุนเรา</span>
                </button>
                <button onclick="switchTab('stats')" id="btn-tab-stats" class="nav-btn w-full flex items-center space-x-3 px-4 py-3 rounded-2xl text-sm font-semibold transition hover:bg-white/10 text-gray-300">
                    <span>📊</span><span data-i18n="menu_stats">สถิติแต้ม</span>
                </button>
                <button onclick="switchTab('redeem')" id="btn-tab-redeem" class="nav-btn w-full flex items-center space-x-3 px-4 py-3 rounded-2xl text-sm font-semibold transition hover:bg-white/10 text-gray-300">
                    <span>🎁</span><span data-i18n="menu_redeem">รับแลกรางวัล</span>
                </button>
                <button onclick="switchTab('settings')" id="btn-tab-settings" class="nav-btn w-full flex items-center space-x-3 px-4 py-3 rounded-2xl text-sm font-semibold transition hover:bg-white/10 text-gray-300">
                    <span>⚙️</span><span data-i18n="menu_settings">ตั้งค่าโปรไฟล์</span>
                </button>
                <button onclick="logout()" class="w-full bg-red-500/20 text-red-300 py-2.5 rounded-2xl text-xs font-semibold transition" data-i18n="menu_logout">🚪 ออกจากระบบ</button>
            </nav>
        </aside>

        <!-- MAIN -->
        <main class="flex-grow">
            <!-- TAB 1 -->
            <div id="tab-home" class="tab-content block space-y-6">
                <div class="glass-panel p-6 md:p-8 rounded-3xl neon-glow-card space-y-4">
                    <h1 class="text-2xl md:text-4xl font-extrabold neon-text mb-2" data-i18n="home_title">ยินดีต้อนรับสู่ ZENOPHONE × RX Script</h1>
                    <p class="text-gray-300 text-sm" data-i18n="home_desc">เลือกทำภารกิจ เช็คอินรายวัน 120 ด่าน, ตอบคำถามสุดปั่น, ค้นหาของ, มินิเกมสุ่มของ และเกม XO ออนไลน์!</p>
                    
                    <div class="grid grid-cols-1 sm:grid-cols-2 gap-4 pt-4 border-t border-pink-500/30">
                        <div class="bg-black/50 border border-pink-500/40 p-4 rounded-2xl flex items-center space-x-4">
                            <div class="text-3xl">👥</div>
                            <div>
                                <div class="text-xs text-gray-400" data-i18n="stat_total_users">สมาชิกทั้งหมดในระบบ</div>
                                <div id="stat-total-users" class="text-xl font-extrabold text-pink-300">0 คน</div>
                            </div>
                        </div>
                        <div class="bg-black/50 border border-pink-500/40 p-4 rounded-2xl flex items-center space-x-4">
                            <div class="text-3xl animate-pulse">🟢</div>
                            <div>
                                <div class="text-xs text-gray-400" data-i18n="stat_online_users">กำลังออนไลน์ขณะนี้</div>
                                <div id="stat-online-users" class="text-xl font-extrabold text-green-400">1 คน</div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>

            <!-- TAB 2: กิจกรรม -->
            <div id="tab-activities" class="tab-content hidden space-y-6">
                <div class="glass-panel p-6 rounded-3xl neon-glow-card">
                    <h2 class="text-2xl font-extrabold neon-text mb-6" data-i18n="menu_activities">กิจกรรมทั้งหมด</h2>
                    <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
                        <div onclick="openCheckinModal()" class="bg-black/40 border border-pink-500/30 p-5 rounded-2xl cursor-pointer hover:bg-pink-950/30 transition">
                            <div class="text-3xl mb-2">📅</div>
                            <h3 class="font-bold text-base text-pink-300" data-i18n="act_checkin_title">เช็คอินรายวัน (120 ด่าน)</h3>
                            <p class="text-xs text-gray-400" data-i18n="act_checkin_desc">เช็คอินวันละ 1 ด่าน รีเซ็ตทุก 24 ชม.</p>
                        </div>
                        <div onclick="openTrollQuiz()" class="bg-black/40 border border-pink-500/30 p-5 rounded-2xl cursor-pointer hover:bg-pink-950/30 transition">
                            <div class="text-3xl mb-2">🤪</div>
                            <h3 class="font-bold text-base text-pink-300" data-i18n="act_quiz_title">ตอบคำถามสุดปั่น</h3>
                            <p class="text-xs text-gray-400" data-i18n="act_quiz_desc">200 คำถามต่อวัน ถูก +5 PTS, ผิด -5 PTS</p>
                        </div>
                        <div onclick="openItemSearch()" class="bg-black/40 border border-pink-500/30 p-5 rounded-2xl cursor-pointer hover:bg-pink-950/30 transition">
                            <div class="text-3xl mb-2">🔍</div>
                            <h3 class="font-bold text-base text-pink-300" data-i18n="act_search_title">ค้นหาของ</h3>
                            <p class="text-xs text-gray-400" data-i18n="act_search_desc">สุ่มกล่องสมบัติ (ลุ้นรับแต้ม หรือโดนลด 10 แต้ม!)</p>
                        </div>
                        <div onclick="openGachaModal()" class="bg-black/40 border border-pink-500/30 p-5 rounded-2xl cursor-pointer hover:bg-pink-950/30 transition">
                            <div class="text-3xl mb-2">📦</div>
                            <h3 class="font-bold text-base text-pink-300" data-i18n="act_gacha_title">มินิเกมสุ่มของ (สุ่มการ์ด)</h3>
                            <p class="text-xs text-gray-400" data-i18n="act_gacha_desc">สุ่มการ์ดทอง, ปกติ, หรือการ์ดลดแต้ม!</p>
                        </div>
                    </div>
                </div>
            </div>

            <!-- TAB 3: เกม XO ออนไลน์ -->
            <div id="tab-xo" class="tab-content hidden space-y-6">
                <div class="glass-panel p-6 rounded-3xl neon-glow-card space-y-6">
                    <div class="text-center">
                        <h2 class="text-2xl md:text-3xl font-extrabold neon-text">🎮 เกม XO ออนไลน์ 2 คน</h2>
                        <p class="text-gray-300 text-xs mt-1">สร้างห้อง (บัญชีต้องมีอายุเกิน 20 วัน), ดูห้องทั้งหมดเพื่อเข้าร่วม หรือกรอก Room ID ได้ทันที!</p>
                    </div>

                    <!-- เมนูสร้าง/เข้าร่วมห้อง / ดูห้องทั้งหมด -->
                    <div id="xo-lobby" class="grid grid-cols-1 md:grid-cols-2 gap-4">
                        <div class="bg-black/50 border border-pink-500/30 p-5 rounded-2xl space-y-3 text-center">
                            <div class="text-3xl">🏠</div>
                            <h3 class="font-bold text-pink-300 text-sm">สร้างห้องใหม่ (อายุบัญชีต้อง &gt; 20 วัน)</h3>
                            <p class="text-xs text-gray-400">สร้างห้องแล้วรอเพื่อนจอยอัตโนมัติ</p>
                            <button onclick="createXORoom()" class="w-full bg-pink-600 hover:bg-pink-500 text-white font-bold py-2.5 rounded-xl text-xs transition">✨ สร้างห้องเล่นเกม</button>
                        </div>
                        <div class="bg-black/50 border border-pink-500/30 p-5 rounded-2xl space-y-3 text-center">
                            <div class="text-3xl">🔑</div>
                            <h3 class="font-bold text-purple-300 text-sm">เข้าร่วมห้องเพื่อน / ดูห้องทั้งหมด</h3>
                            <div class="flex gap-2">
                                <input id="xo-join-id" type="text" placeholder="ROOM ID" class="w-2/3 bg-black/80 border border-pink-500/40 rounded-xl px-3 py-2 text-xs text-center text-white focus:outline-none">
                                <button onclick="joinXORoom()" class="w-1/3 bg-purple-600 hover:bg-purple-500 text-white font-bold py-2 rounded-xl text-xs transition">🚀 เข้า</button>
                            </div>
                            <button onclick="openRoomListModal()" class="w-full bg-indigo-600 hover:bg-indigo-500 text-white font-bold py-2.5 rounded-xl text-xs transition">📋 ดูห้องทั้งหมด (Room List)</button>
                        </div>
                    </div>

                    <!-- หน้าจอรอผู้เล่น หรือ กระดานเกม -->
                    <div id="xo-game-board-panel" class="hidden space-y-4">
                        <div class="bg-black/60 border border-pink-500/40 p-4 rounded-2xl flex flex-col sm:flex-row justify-between items-center gap-3">
                            <div>
                                <span class="text-xs text-gray-400">รหัสห้อง (ROOM ID): </span>
                                <span id="xo-current-room-id" class="text-base font-extrabold text-pink-300 tracking-wider">------</span>
                            </div>
                            <div id="xo-turn-status" class="text-xs font-bold text-yellow-300 animate-pulse">⏳ กำลังรอผู้เล่นอีกคนเข้ามา...</div>
                            <div class="flex gap-2">
                                <button id="btn-close-room" onclick="closeXORoom()" class="hidden bg-red-600/30 hover:bg-red-600/50 text-red-300 border border-red-500/40 px-3 py-1.5 rounded-xl text-xs transition">🔒 ปิดห้อง</button>
                                <button onclick="leaveXORoom()" class="bg-red-500/20 hover:bg-red-500/40 text-red-300 px-3 py-1.5 rounded-xl text-xs transition">❌ ออกจากห้อง</button>
                            </div>
                        </div>

                        <!-- แสดงรายชื่อผู้เล่นในห้องพร้อมแถบเน็ตและเลขปิง -->
                        <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
                            <div class="bg-black/40 border border-pink-500/30 p-3 rounded-xl flex items-center justify-between">
                                <div class="flex items-center space-x-2">
                                    <span class="text-xs bg-pink-500/20 text-pink-300 px-2 py-0.5 rounded font-bold">HOST (X)</span>
                                    <span id="xo-host-name" class="text-xs font-bold text-white">-</span>
                                </div>
                                <div class="flex items-center space-x-2 text-[11px]">
                                    <span id="xo-host-signal">📶 ดีมาก</span>
                                    <span id="xo-host-ping" class="text-green-400 font-mono font-bold">-- ms</span>
                                </div>
                            </div>
                            <div class="bg-black/40 border border-purple-500/30 p-3 rounded-xl flex items-center justify-between">
                                <div class="flex items-center space-x-2">
                                    <span class="text-xs bg-purple-500/20 text-purple-300 px-2 py-0.5 rounded font-bold">GUEST (O)</span>
                                    <span id="xo-guest-name" class="text-xs font-bold text-white">รอผู้เล่น...</span>
                                </div>
                                <div class="flex items-center space-x-2 text-[11px]">
                                    <span id="xo-guest-signal">📶 --</span>
                                    <span id="xo-guest-ping" class="text-gray-400 font-mono font-bold">-- ms</span>
                                </div>
                            </div>
                        </div>

                        <!-- กระดาน XO 3x3 -->
                        <div class="grid grid-cols-3 gap-3 max-w-xs mx-auto my-4">
                            <button onclick="makeXOMove(0)" id="xo-cell-0" class="h-24 bg-black/80 border-2 border-pink-500/40 rounded-2xl text-4xl font-extrabold flex items-center justify-center hover:bg-pink-950/40 transition"></button>
                            <button onclick="makeXOMove(1)" id="xo-cell-1" class="h-24 bg-black/80 border-2 border-pink-500/40 rounded-2xl text-4xl font-extrabold flex items-center justify-center hover:bg-pink-950/40 transition"></button>
                            <button onclick="makeXOMove(2)" id="xo-cell-2" class="h-24 bg-black/80 border-2 border-pink-500/40 rounded-2xl text-4xl font-extrabold flex items-center justify-center hover:bg-pink-950/40 transition"></button>
                            <button onclick="makeXOMove(3)" id="xo-cell-3" class="h-24 bg-black/80 border-2 border-pink-500/40 rounded-2xl text-4xl font-extrabold flex items-center justify-center hover:bg-pink-950/40 transition"></button>
                            <button onclick="makeXOMove(4)" id="xo-cell-4" class="h-24 bg-black/80 border-2 border-pink-500/40 rounded-2xl text-4xl font-extrabold flex items-center justify-center hover:bg-pink-950/40 transition"></button>
                            <button onclick="makeXOMove(5)" id="xo-cell-5" class="h-24 bg-black/80 border-2 border-pink-500/40 rounded-2xl text-4xl font-extrabold flex items-center justify-center hover:bg-pink-950/40 transition"></button>
                            <button onclick="makeXOMove(6)" id="xo-cell-6" class="h-24 bg-black/80 border-2 border-pink-500/40 rounded-2xl text-4xl font-extrabold flex items-center justify-center hover:bg-pink-950/40 transition"></button>
                            <button onclick="makeXOMove(7)" id="xo-cell-7" class="h-24 bg-black/80 border-2 border-pink-500/40 rounded-2xl text-4xl font-extrabold flex items-center justify-center hover:bg-pink-950/40 transition"></button>
                            <button onclick="makeXOMove(8)" id="xo-cell-8" class="h-24 bg-black/80 border-2 border-pink-500/40 rounded-2xl text-4xl font-extrabold flex items-center justify-center hover:bg-pink-950/40 transition"></button>
                        </div>

                        <!-- ระบบแชทพิมพ์คุยกัน & ระบบไมค์ -->
                        <div class="bg-black/60 border border-pink-500/30 p-4 rounded-2xl space-y-3">
                            <div class="flex justify-between items-center">
                                <h3 class="font-bold text-xs text-pink-300">💬 แชทพูดคุยภายในห้อง & ระบบไมค์เสียง</h3>
                                <button onclick="toggleVoiceChat()" id="mic-toggle-btn" class="bg-pink-600 hover:bg-pink-500 text-white px-3 py-1 rounded-xl text-[11px] transition">🎙️ เปิดไมค์พูดคุย (ปิดอยู่)</button>
                            </div>
                            <div id="room-chat-box" class="h-32 bg-black/80 border border-pink-500/20 rounded-xl p-3 overflow-y-auto space-y-1 text-xs text-gray-200">
                                <div class="text-gray-500 italic">ยินดีต้อนรับสู่ห้องแชทเกม XO...</div>
                            </div>
                            <div class="flex gap-2">
                                <input id="room-chat-input" type="text" placeholder="พิมพ์ข้อความคุยกัน (ระวังคำหยาบ ระบบมีบทลงโทษ!)..." class="flex-grow bg-black/80 border border-pink-500/40 rounded-xl px-3 py-2 text-xs text-white focus:outline-none">
                                <button onclick="sendRoomChat()" class="bg-pink-600 hover:bg-pink-500 text-white font-bold px-4 py-2 rounded-xl text-xs transition">📤 ส่ง</button>
                            </div>
                        </div>
                    </div>
                </div>
            </div>

            <!-- TAB SUPPORT -->
            <div id="tab-support" class="tab-content hidden space-y-6">
                <div class="glass-panel p-6 md:p-8 rounded-3xl neon-glow-card text-center space-y-4">
                    <div class="w-16 h-16 bg-pink-500/20 border border-pink-500/50 rounded-full flex items-center justify-center text-3xl mx-auto neon-glow-btn">💖</div>
                    <h2 class="text-2xl font-extrabold neon-text" data-i18n="support_title">สนับสนุนผู้พัฒนา (Support Us)</h2>
                    <p class="text-xs text-gray-300 max-w-md mx-auto" data-i18n="support_desc">หากชื่นชอบผลงานพอร์ทัลและสคริปต์ของเรา สามารถสนับสนุนเป็นกำลังใจได้ตามความสะดวกครับ</p>
                    <div class="bg-black/60 border border-pink-500/40 p-5 rounded-2xl max-w-sm mx-auto space-y-2">
                        <div class="text-xs text-gray-400" data-i18n="support_wallet">เบอร์ TrueMoney Wallet:</div>
                        <div class="text-2xl font-extrabold text-pink-300 tracking-wider">0624792643</div>
                        <div class="text-[11px] text-purple-300 pt-2 border-t border-pink-500/20" data-i18n="support_note">รับเฉพาะวอเล็ต ตามจำนวนที่ท่านจ่ายไหว ขอบคุณมากครับ! 🙏</div>
                    </div>
                </div>
            </div>

            <!-- TAB STATS -->
            <div id="tab-stats" class="tab-content hidden space-y-6">
                <div class="glass-panel p-6 rounded-3xl neon-glow-card">
                    <h2 class="text-2xl font-extrabold neon-text mb-4" data-i18n="menu_stats">สถิติคะแนน</h2>
                    <div id="stat-score" class="text-3xl font-extrabold text-pink-400">0 PTS</div>
                </div>
            </div>

            <!-- TAB REDEEM -->
            <div id="tab-redeem" class="tab-content hidden space-y-6">
                <div class="glass-panel p-6 md:p-8 rounded-3xl neon-glow-card">
                    <h2 class="text-2xl font-extrabold neon-text mb-2" data-i18n="redeem_title">🎁 โซนรับแลกรางวัล (แลกเวลาใช้งาน)</h2>
                    <p class="text-xs text-gray-300 mb-6" data-i18n="redeem_desc">เลือกเวลาที่คุณต้องการแลกด้วยแต้มสะสมของคุณ:</p>
                    
                    <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 mb-6">
                        <div class="bg-black/40 border border-pink-500/30 p-4 rounded-2xl flex flex-col justify-between">
                            <div>
                                <div class="text-xl font-bold text-pink-300 mb-1">🕒 15 นาที</div>
                                <div class="text-sm font-semibold text-purple-300 mb-3">50 PTS</div>
                            </div>
                            <button onclick="redeemTime('15 นาที', 50)" class="w-full bg-pink-600 hover:bg-pink-500 text-white font-bold py-2 rounded-xl text-xs transition" data-i18n="btn_redeem">รับแลก</button>
                        </div>
                        <div class="bg-black/40 border border-pink-500/30 p-4 rounded-2xl flex flex-col justify-between">
                            <div>
                                <div class="text-xl font-bold text-pink-300 mb-1">🕒 30 นาที</div>
                                <div class="text-sm font-semibold text-purple-300 mb-3">100 PTS</div>
                            </div>
                            <button onclick="redeemTime('30 นาที', 100)" class="w-full bg-pink-600 hover:bg-pink-500 text-white font-bold py-2 rounded-xl text-xs transition" data-i18n="btn_redeem">รับแลก</button>
                        </div>
                        <div class="bg-black/40 border border-pink-500/30 p-4 rounded-2xl flex flex-col justify-between">
                            <div>
                                <div class="text-xl font-bold text-pink-300 mb-1">🕒 45 นาที</div>
                                <div class="text-sm font-semibold text-purple-300 mb-3">150 PTS</div>
                            </div>
                            <button onclick="redeemTime('45 นาที', 150)" class="w-full bg-pink-600 hover:bg-pink-500 text-white font-bold py-2 rounded-xl text-xs transition" data-i18n="btn_redeem">รับแลก</button>
                        </div>
                        <div class="bg-black/40 border border-pink-500/30 p-4 rounded-2xl flex flex-col justify-between">
                            <div>
                                <div class="text-xl font-bold text-pink-300 mb-1">🕒 1 ชั่วโมง</div>
                                <div class="text-sm font-semibold text-purple-300 mb-3">200 PTS</div>
                            </div>
                            <button onclick="redeemTime('1 ชั่วโมง', 200)" class="w-full bg-pink-600 hover:bg-pink-500 text-white font-bold py-2 rounded-xl text-xs transition" data-i18n="btn_redeem">รับแลก</button>
                        </div>
                        <div class="bg-black/40 border border-pink-500/30 p-4 rounded-2xl flex flex-col justify-between">
                            <div>
                                <div class="text-xl font-bold text-pink-300 mb-1">🕒 1 ชั่วโมง 30 นาที</div>
                                <div class="text-sm font-semibold text-purple-300 mb-3">300 PTS</div>
                            </div>
                            <button onclick="redeemTime('1 ชั่วโมง 30 นาที', 300)" class="w-full bg-pink-600 hover:bg-pink-500 text-white font-bold py-2 rounded-xl text-xs transition" data-i18n="btn_redeem">รับแลก</button>
                        </div>
                        <div class="bg-black/40 border border-pink-500/30 p-4 rounded-2xl flex flex-col justify-between">
                            <div>
                                <div class="text-xl font-bold text-pink-300 mb-1">🕒 2 ชั่วโมง (สูงสุด)</div>
                                <div class="text-sm font-semibold text-purple-300 mb-3">400 PTS</div>
                            </div>
                            <button onclick="redeemTime('2 ชั่วโมง (สูงสุด)', 400)" class="w-full bg-pink-600 hover:bg-pink-500 text-white font-bold py-2 rounded-xl text-xs transition" data-i18n="btn_redeem">รับแลก</button>
                        </div>
                    </div>

                    <div id="redeem-link-container" class="hidden bg-black/60 border border-pink-500/50 p-4 rounded-2xl space-y-3">
                        <h3 class="font-bold text-sm text-pink-300" data-i18n="redeem_link_title">✨ ลิงก์และข้อมูลการแลกรับของคุณ:</h3>
                        <div>
                            <label class="block text-[11px] text-gray-400 mb-1" data-i18n="redeem_link_label">ลิงก์สำหรับส่งข้อมูล:</label>
                            <input id="redeem-url-output" type="text" readonly class="w-full bg-black/80 border border-pink-500/30 rounded-xl p-2.5 text-xs text-pink-300 focus:outline-none mb-2">
                            <button onclick="copyRedeemLink()" class="w-full bg-pink-600 hover:bg-pink-500 text-white font-bold py-2 rounded-xl text-xs transition mb-3" data-i18n="btn_copy_link">🔗 คัดลอกลิงก์</button>
                        </div>
                        <div>
                            <label class="block text-[11px] text-gray-400 mb-1" data-i18n="redeem_text_label">ข้อความรายละเอียด:</label>
                            <textarea id="redeem-text-output" readonly rows="3" class="w-full bg-black/80 border border-pink-500/30 rounded-xl p-2.5 text-xs text-pink-200 focus:outline-none mb-2"></textarea>
                            <button onclick="copyRedeemText()" class="w-full bg-purple-600 hover:bg-purple-500 text-white font-bold py-2 rounded-xl text-xs transition" data-i18n="btn_copy_text">📋 คัดลอกข้อความทั้งหมด</button>
                        </div>
                    </div>
                </div>
            </div>

            <!-- TAB SETTINGS -->
            <div id="tab-settings" class="tab-content hidden space-y-6">
                <div class="glass-panel p-6 rounded-3xl neon-glow-card space-y-4">
                    <h2 class="text-2xl font-extrabold neon-text mb-4" data-i18n="menu_settings">ตั้งค่าโปรไฟล์</h2>
                    <div>
                        <label class="block text-xs font-semibold text-pink-300 mb-1" data-i18n="setting_user_label">ชื่อผู้ใช้งาน (USERNAME)</label>
                        <input id="setting-username" type="text" class="w-full bg-black/60 border border-pink-500/40 rounded-xl px-4 py-2.5 text-sm text-white focus:outline-none">
                    </div>
                    <div>
                        <label class="block text-xs font-semibold text-pink-300 mb-1" data-i18n="setting_avatar_label">ลิงก์รูปโปรไฟล์ (AVATAR URL)</label>
                        <input id="setting-avatar" type="text" class="w-full bg-black/60 border border-pink-500/40 rounded-xl px-4 py-2.5 text-sm text-white focus:outline-none">
                    </div>
                    <div>
                        <label class="block text-xs font-semibold text-pink-300 mb-1" data-i18n="setting_lang_label">ภาษา (LANGUAGE)</label>
                        <select id="setting-language" class="w-full bg-black/60 border border-pink-500/40 rounded-xl px-4 py-2.5 text-sm text-white focus:outline-none">
                            <option value="th">🇹🇭 ภาษาไทย (Thai)</option>
                            <option value="en">🇬🇧 English</option>
                            <option value="jp">🇯🇵 日本語 (Japanese)</option>
                        </select>
                    </div>
                    <button onclick="saveProfileSettings()" class="w-full bg-pink-600 hover:bg-pink-500 text-white font-bold py-3 rounded-xl text-xs transition" data-i18n="btn_save">บันทึก</button>
                </div>
            </div>
        </main>
    </div>

    <!-- MODAL: ดูห้องทั้งหมด (Room List Modal) -->
    <div id="room-list-modal" class="fixed inset-0 z-50 bg-black/85 flex items-center justify-center p-4 hidden">
        <div class="glass-panel p-6 rounded-3xl w-full max-w-lg space-y-4 border border-pink-500/50">
            <div class="flex justify-between items-center pb-2 border-b border-pink-500/30">
                <h3 class="font-extrabold text-pink-300 text-base">📋 รายชื่อห้องเกม XO ทั้งหมด</h3>
                <button onclick="document.getElementById('room-list-modal').classList.add('hidden')" class="text-xs text-gray-400 hover:text-white">❌ ปิด</button>
            </div>
            <div id="room-list-container" class="space-y-2 max-h-60 overflow-y-auto">
                <div class="text-center text-xs text-gray-400 py-4">กำลังโหลดรายชื่อห้อง...</div>
            </div>
            <button onclick="fetchRoomList()" class="w-full bg-pink-600/30 hover:bg-pink-600/50 text-pink-200 border border-pink-500/40 py-2 rounded-xl text-xs transition">🔄 รีเฟรชรายชื่อห้อง</button>
        </div>
    </div>

    <!-- MODAL: แจ้งเตือนการแบนระบบออโต้คลิกหรือคำหยาบ -->
    <div id="autoclick-ban-modal" class="fixed inset-0 z-50 bg-black/95 flex items-center justify-center p-4 hidden">
        <div class="glass-panel p-8 rounded-3xl w-full max-w-md text-center space-y-4 border border-red-500">
            <div class="text-5xl">🚨</div>
            <h3 id="ban-modal-title" class="font-extrabold text-red-400 text-xl">แจ้งเตือนระบบความปลอดภัย</h3>
            <p id="autoclick-ban-reason" class="text-xs text-gray-300">บัญชีของคุณถูกระงับการใช้งาน</p>
            <button onclick="logout()" class="w-full bg-red-600 hover:bg-red-500 text-white font-bold py-3 rounded-xl text-xs transition">🚪 ออกจากระบบ</button>
        </div>
    </div>

    <!-- MODAL: เช็คอิน -->
    <div id="checkin-modal" class="fixed inset-0 z-50 bg-black/80 flex items-center justify-center p-4 hidden">
        <div class="glass-panel p-6 rounded-3xl w-full max-w-md text-center">
            <h3 class="font-extrabold text-pink-300 text-base mb-2" data-i18n="act_checkin_title">📅 เช็คอินรายวัน (120 ด่าน)</h3>
            <div class="text-2xl font-bold text-pink-400 mb-2" id="current-checkin-level">ด่านที่ 1 / 120</div>
            <div id="checkin-status-msg" class="text-xs text-yellow-300 mb-4"></div>
            <button id="btn-do-checkin" onclick="doCheckin()" class="w-full bg-pink-600 text-white font-bold py-3 rounded-xl text-xs" data-i18n="btn_checkin">เช็คอินรับแต้ม (+20 PTS)</button>
            <button onclick="document.getElementById('checkin-modal').classList.add('hidden')" class="mt-3 text-xs text-gray-400" data-i18n="btn_close">ปิด</button>
        </div>
    </div>

    <!-- MODAL: ตอบคำถามสุดปั่น -->
    <div id="troll-modal" class="fixed inset-0 z-50 bg-black/80 flex items-center justify-center p-4 hidden">
        <div class="glass-panel p-6 rounded-3xl w-full max-w-lg text-center">
            <div class="flex justify-between items-center mb-3 pb-2 border-b border-pink-500/35">
                <h3 class="font-extrabold text-pink-300 text-base" data-i18n="act_quiz_title">🤪 ตอบคำถามสุดปั่น</h3>
                <span id="quiz-counter" class="text-xs text-purple-300 font-semibold">ข้อที่ 1 / 200</span>
            </div>
            <div id="quiz-question" class="text-sm font-semibold bg-black/40 p-4 rounded-2xl mb-3 text-left"></div>
            <div id="quiz-options" class="grid grid-cols-1 gap-2 mb-3"></div>
            <div id="quiz-result" class="mt-2 text-center text-sm font-bold hidden"></div>
            <button onclick="document.getElementById('troll-modal').classList.add('hidden')" class="mt-2 text-xs text-gray-400 w-full text-center" data-i18n="btn_close">ปิดหน้าต่าง</button>
        </div>
    </div>

    <!-- MODAL: ค้นหาของ -->
    <div id="search-modal" class="fixed inset-0 z-50 bg-black/80 flex items-center justify-center p-4 hidden">
        <div class="glass-panel p-6 rounded-3xl w-full max-w-md text-center">
            <h3 class="font-extrabold text-pink-300 text-base mb-3" data-i18n="act_search_title">🔍 ค้นหาของ (ลุ้นรับแต้ม หรือโดนลดแต้ม!)</h3>
            <div class="grid grid-cols-3 gap-3 mb-4">
                <button onclick="pickSearchBox()" class="bg-black/60 p-6 rounded-2xl text-3xl hover:bg-pink-950 transition">📦</button>
                <button onclick="pickSearchBox()" class="bg-black/60 p-6 rounded-2xl text-3xl hover:bg-pink-950 transition">📦</button>
                <button onclick="pickSearchBox()" class="bg-black/60 p-6 rounded-2xl text-3xl hover:bg-pink-950 transition">📦</button>
            </div>
            <div id="search-result" class="text-sm font-bold min-h-[2rem]"></div>
            <button onclick="document.getElementById('search-modal').classList.add('hidden')" class="mt-3 text-xs text-gray-400" data-i18n="btn_close">ปิด</button>
        </div>
    </div>

    <!-- MODAL: สุ่มของ (GACHA) -->
    <div id="gacha-modal" class="fixed inset-0 z-50 bg-black flex flex-col items-center justify-center p-4 hidden">
        <div id="gacha-menu" class="text-center space-y-4">
            <h3 class="text-2xl font-extrabold neon-text" data-i18n="act_gacha_title">📦 มินิเกมสุ่มการ์ดพิเศษ</h3>
            <p class="text-xs text-gray-300" data-i18n="gacha_rates">ทอง 5% (+40 PTS) | ระบบโหด 1% (+300 PTS) | ปกติ 52% (+10 PTS) | ลดแต้ม 50% (-10 PTS) | เกลือ 51% (0 PTS)</p>
            <div class="flex gap-4 justify-center">
                <button onclick="doGacha(1)" class="bg-pink-600 text-white font-bold py-3 px-6 rounded-xl text-xs" data-i18n="gacha_btn_1">สุ่ม 1 รอบ (5 แต้ม)</button>
                <button onclick="doGacha(10)" class="bg-purple-600 text-white font-bold py-3 px-6 rounded-xl text-xs" data-i18n="gacha_btn_10">สุ่ม 10 รอบ (20 แต้ม)</button>
            </div>
            <button onclick="closeGachaModal()" class="block mx-auto mt-4 text-xs text-gray-400" data-i18n="btn_close">ปิดหน้าต่าง</button>
        </div>

        <div id="gacha-animation" class="hidden inset-0 absolute bg-black flex flex-col items-center justify-center z-50">
            <img src="https://media1.giphy.com/media/vt4UyTpxPLtytijrIQ/giphy.gif" class="w-full max-w-lg h-auto object-contain" alt="Gacha Anim">
            <p class="text-sm text-pink-300 mt-4 animate-pulse" data-i18n="gacha_loading">กำลังสุ่มเปิดการ์ด...</p>
        </div>

        <div id="brutal-gif-overlay" class="hidden inset-0 absolute bg-black flex flex-col items-center justify-center z-50 p-4">
            <img src="https://media4.giphy.com/media/hG6lcWJqjUbz76NP3y/giphy.gif" class="w-full h-full object-cover absolute inset-0" alt="Brutal Card Anim">
            <div class="absolute bottom-10 z-20 text-center bg-black/80 px-6 py-4 rounded-2xl border border-pink-500/50 space-y-2">
                <p class="text-lg font-extrabold text-yellow-300 animate-bounce" data-i18n="brutal_alert">⚡ ตื่นตาตื่นใจ! ได้รับการ์ดระบบโหด (+300 แต้ม)! ⚡</p>
                <div class="text-base font-extrabold rainbow-animation" data-i18n="brutal_rainbow">ดูสิว่าคุณได้กาศอะไร</div>
            </div>
        </div>

        <div id="gacha-result-view" class="hidden text-center space-y-4 max-w-md w-full z-20">
            <div id="gacha-gif-gold-container" class="hidden">
                <img src="https://media3.giphy.com/media/O4dW6bffssa1somUWY/giphy.gif" class="w-full h-48 object-contain mb-2" alt="Gold Anim">
            </div>
            <div id="gacha-result-text" class="text-base font-bold text-pink-300 bg-black/80 p-5 rounded-2xl border border-pink-500/50"></div>
            <button onclick="resetGachaView()" class="bg-white/20 text-white text-xs font-semibold py-2.5 px-6 rounded-xl" data-i18n="btn_retry">สุ่มอีกครั้ง</button>
            <button onclick="closeGachaModal()" class="block mx-auto text-xs text-gray-400 mt-2" data-i18n="btn_back_menu">กลับสู่เมนูหลัก</button>
        </div>
    </div>

    <script>
        const translations = {
            th: {
                score_label: "แต้มสะสม",
                playtime_label: "เวลาเล่น",
                menu_home: "หน้าหลัก (Dashboard)",
                menu_activities: "กิจกรรมทั้งหมด",
                menu_xo: "เกม XO ออนไลน์",
                menu_support: "สนับสนุนเรา",
                menu_stats: "สถิติแต้ม",
                menu_redeem: "รับแลกรางวัล",
                menu_settings: "ตั้งค่าโปรไฟล์",
                menu_logout: "🚪 ออกจากระบบ",
                home_title: "ยินดีต้อนรับสู่ ZENOPHONE × RX Script",
                home_desc: "เลือกทำภารกิจ เช็คอินรายวัน 120 ด่าน, ตอบคำถามสุดปั่น, ค้นหาของ, มินิเกมสุ่มของ และเกม XO ออนไลน์!",
                stat_total_users: "สมาชิกทั้งหมดในระบบ",
                stat_online_users: "กำลังออนไลน์ขณะนี้",
                act_checkin_title: "เช็คอินรายวัน (120 ด่าน)",
                act_checkin_desc: "เช็คอินวันละ 1 ด่าน รีเซ็ตทุก 24 ชม.",
                act_quiz_title: "ตอบคำถามสุดปั่น",
                act_quiz_desc: "200 คำถามต่อวัน ถูก +5 PTS, ผิด -5 PTS",
                act_search_title: "ค้นหาของ",
                act_search_desc: "สุ่มกล่องสมบัติ (ลุ้นรับแต้ม หรือโดนลด 10 แต้ม!)",
                act_gacha_title: "มินิเกมสุ่มของ (สุ่มการ์ด)",
                act_gacha_desc: "สุ่มการ์ดทอง, ปกติ, หรือการ์ดลดแต้ม!",
                support_title: "สนับสนุนผู้พัฒนา (Support Us)",
                support_desc: "หากชื่นชอบผลงานพอร์ทัลและสคริปต์ของเรา สามารถสนับสนุนเป็นกำลังใจได้ตามความสะดวกครับ",
                support_wallet: "เบอร์ TrueMoney Wallet:",
                support_note: "รับเฉพาะวอเล็ต ตามจำนวนที่ท่านจ่ายไหว ขอบคุณมากครับ! 🙏",
                redeem_title: "🎁 โซนรับแลกรางวัล (แลกเวลาใช้งาน)",
                redeem_desc: "เลือกเวลาที่คุณต้องการแลกด้วยแต้มสะสมของคุณ:",
                btn_redeem: "รับแลก",
                redeem_link_title: "✨ ลิงก์และข้อมูลการแลกรับของคุณ:",
                redeem_link_label: "ลิงก์สำหรับส่งข้อมูล:",
                btn_copy_link: "🔗 คัดลอกลิงก์",
                redeem_text_label: "ข้อความรายละเอียด:",
                btn_copy_text: "📋 คัดลอกข้อความทั้งหมด",
                setting_user_label: "ชื่อผู้ใช้งาน (USERNAME)",
                setting_avatar_label: "ลิงก์รูปโปรไฟล์ (AVATAR URL)",
                setting_lang_label: "ภาษา (LANGUAGE)",
                btn_save: "บันทึก",
                btn_checkin: "เช็คอินรับแต้ม (+20 PTS)",
                btn_close: "ปิด",
                gacha_rates: "ทอง 5% (+40 PTS) | ระบบโหด 1% (+300 PTS) | ปกติ 52% (+10 PTS) | ลดแต้ม 50% (-10 PTS) | เกลือ 51% (0 PTS)",
                gacha_btn_1: "สุ่ม 1 รอบ (5 แต้ม)",
                gacha_btn_10: "สุ่ม 10 รอบ (20 แต้ม)",
                gacha_loading: "กำลังสุ่มเปิดการ์ด...",
                brutal_alert: "⚡ ตื่นตาตื่นใจ! ได้รับการ์ดระบบโหด (+300 แต้ม)! ⚡",
                brutal_rainbow: "ดูสิว่าคุณได้กาศอะไร",
                btn_retry: "สุ่มอีกครั้ง",
                btn_back_menu: "กลับสู่เมนูหลัก"
            },
            en: {
                score_label: "Total Points",
                playtime_label: "Playtime",
                menu_home: "Dashboard",
                menu_activities: "All Activities",
                menu_xo: "Online XO Game",
                menu_support: "Support Us",
                menu_stats: "Points Stats",
                menu_redeem: "Redeem Rewards",
                menu_settings: "Profile Settings",
                menu_logout: "🚪 Logout",
                home_title: "Welcome to ZENOPHONE × RX Script",
                home_desc: "Choose missions, daily check-in (120 levels), trivia quiz, item search, gacha minigames, and Online XO Game!",
                stat_total_users: "Total System Users",
                stat_online_users: "Online Right Now",
                act_checkin_title: "Daily Check-in (120 Levels)",
                act_checkin_desc: "1 check-in per day, resets every 24 hours.",
                act_quiz_title: "Troll Trivia Quiz",
                act_quiz_desc: "200 questions daily: Correct +5 PTS, Wrong -5 PTS",
                act_search_title: "Item Search",
                act_search_desc: "Random treasure box (win points or lose 10 points!)",
                act_gacha_title: "Gacha Card Minigame",
                act_gacha_desc: "Roll for gold cards, normal cards, or penalty cards!",
                support_title: "Support Us",
                support_desc: "If you love our portal and scripts, feel free to support us as you wish.",
                support_wallet: "TrueMoney Wallet Number:",
                support_note: "Wallet only, any amount is appreciated. Thank you! 🙏",
                redeem_title: "🎁 Redeem Rewards (Time)",
                redeem_desc: "Choose the package you want to redeem with your points:",
                btn_redeem: "Redeem",
                redeem_link_title: "✨ Your Redeem Link & Details:",
                redeem_link_label: "Submission Link:",
                btn_copy_link: "🔗 Copy Link",
                redeem_text_label: "Detail Message:",
                btn_copy_text: "📋 Copy All Text",
                setting_user_label: "USERNAME",
                setting_avatar_label: "AVATAR URL",
                setting_lang_label: "LANGUAGE",
                btn_save: "Save",
                btn_checkin: "Check-in (+20 PTS)",
                btn_close: "Close",
                gacha_rates: "Gold 5% (+40) | Brutal 1% (+300) | Normal 52% (+10) | Penalty 50% (-10) | Salt 51% (0)",
                gacha_btn_1: "Roll 1x (5 PTS)",
                gacha_btn_10: "Roll 10x (20 PTS)",
                gacha_loading: "Rolling cards...",
                brutal_alert: "⚡ Amazing! Received Brutal Card (+300 PTS)! ⚡",
                brutal_rainbow: "Look what card you got",
                btn_retry: "Roll Again",
                btn_back_menu: "Back to Main Menu"
            },
            jp: {
                score_label: "保有ポイント",
                playtime_label: "プレイ時間",
                menu_home: "ダッシュボード",
                menu_activities: "アクティビティ一覧",
                menu_xo: "オンラインXOゲーム",
                menu_support: "開発者支援",
                menu_stats: "ポイント統計",
                menu_redeem: "報酬交換",
                menu_settings: "プロフィール設定",
                menu_logout: "🚪 ログアウト",
                home_title: "ZENOPHONE × RX Script へようこそ",
                home_desc: "デイリーチェックイン、クイズ、宝探し、ガチャミニゲーム、オンラインXOを楽しもう！",
                stat_total_users: "総ユーザー数",
                stat_online_users: "現在のオンライン数",
                act_checkin_title: "デイリーチェックイン (120段階)",
                act_checkin_desc: "1日1回、24時間ごとにリセットされます。",
                act_quiz_title: "おもしろクイズ",
                act_quiz_desc: "毎日200問：正解 +5 PTS、不正解 -5 PTS",
                act_search_title: "アイテム探し",
                act_search_desc: "宝箱をランダムオープン（ポイント獲得 or -10ポイント！）",
                act_gacha_title: "ガチャカードミニゲーム",
                act_gacha_desc: "ゴールドカード、通常カード、ペナルティカードを引こう！",
                support_title: "開発者支援 (Support Us)",
                support_desc: "ポータルやスクリプトをお気に召していただけましたら、ご支援よろしくお願いいたします。",
                support_wallet: "TrueMoney ウォレット番号:",
                support_note: "ウォレットのみ対応、お気持ち程度で構いません。ありがとうございます！ 🙏",
                redeem_title: "🎁 報酬交換ゾーン (利用時間)",
                redeem_desc: "ポイントを使ってお好きな時間プランと交換できます：",
                btn_redeem: "交換する",
                redeem_link_title: "✨ 交換リンクと詳細情報：",
                redeem_link_label: "送信リンク:",
                btn_copy_link: "🔗 リンクをコピー",
                redeem_text_label: "詳細テキスト:",
                btn_copy_text: "📋 すべてのテキストをコピー",
                setting_user_label: "ユーザー名 (USERNAME)",
                setting_avatar_label: "アバター画像URL (AVATAR URL)",
                setting_lang_label: "言語設定 (LANGUAGE)",
                btn_save: "保存",
                btn_checkin: "チェックインして獲得 (+20 PTS)",
                btn_close: "閉じる",
                gacha_rates: "ゴールド 5% (+40) | 激レア 1% (+300) | 通常 52% (+10) | ペナルティ 50% (-10) | ハズレ 51% (0)",
                gacha_btn_1: "1回ガチャ (5 PTS)",
                gacha_btn_10: "10連ガチャ (20 PTS)",
                gacha_loading: "カードを引いています...",
                brutal_alert: "⚡ 凄まじい！激レアシステムカードを獲得 (+300 PTS)！ ⚡",
                brutal_rainbow: "何が当たったか見てみよう",
                btn_retry: "もう一度引く",
                btn_back_menu: "メインメニューに戻る"
            }
        };

        function applyLanguage(lang) {
            const t = translations[lang] || translations['th'];
            document.querySelectorAll('[data-i18n]').forEach(el => {
                const key = el.getAttribute('data-i18n');
                if (t[key]) {
                    el.innerText = t[key];
                }
            });
        }

        const mobileBgs = [
            'https://static.zerochan.net/Chou.Kaguya-hime.full.4655768.jpg',
            'https://static.zerochan.net/Chou.Kaguya-hime.full.4650388.jpg',
            'https://static.zerochan.net/Chou.Kaguya-hime.full.4650378.jpg',
            'https://static.zerochan.net/Chou.Kaguya-hime.full.4681428.jpg'
        ];

        const desktopBgs = [
            'https://static.zerochan.net/Chou.Kaguya-hime.full.4658215.jpg',
            'https://static.zerochan.net/Chou.Kaguya-hime.full.4652474.jpg',
            'https://static.zerochan.net/Chou.Kaguya-hime.full.4650379.jpg',
            'https://static.zerochan.net/Chou.Kaguya-hime.full.4712569.jpg'
        ];

        function updateBackground(index) {
            const isMobile = window.innerWidth < 768;
            const bgUrl = isMobile ? mobileBgs[index % mobileBgs.length] : desktopBgs[index % desktopBgs.length];
            document.body.style.backgroundImage = `url('${bgUrl}')`;
        }

        let currentUser = null;
        window.onload = function() {
            currentUser = JSON.parse(localStorage.getItem('current_logged_user'));
            if (!currentUser) { window.location.href = 'index.html'; return; }
            if (currentUser.isBanned) {
                triggerAutoClickerBan("บัญชีนี้ถูกแบนเนื่องจากทำผิดกฎระบบ (เช่น ใช้คำหยาบเกินกำหนด หรือใช้ออโต้คลิก)");
                return;
            }
            if (currentUser.score === undefined) currentUser.score = 0;
            if (currentUser.sessionStart === undefined) currentUser.sessionStart = Date.now();
            if (currentUser.totalPlaytimeSec === undefined) currentUser.totalPlaytimeSec = 0;
            if (currentUser.checkinDay === undefined) currentUser.checkinDay = 1;
            if (currentUser.lastCheckinTime === undefined) currentUser.lastCheckinTime = 0;
            if (!currentUser.createdAt) currentUser.createdAt = new Date().toISOString();
            if (!currentUser.avatar) currentUser.avatar = 'https://s1.zerochan.net/Chou.Kaguya-hime.600.4652963.jpg';
            if (!currentUser.language) currentUser.language = 'th';
            if (!currentUser.answeredQuestions) currentUser.answeredQuestions = [];
            if (!currentUser.lastQuizDate) currentUser.lastQuizDate = "";
            if (currentUser.badWordWarnings === undefined) currentUser.badWordWarnings = 0;

            applyLanguage(currentUser.language);
            updateProfileUI();
            updateBackground(0);
            fetchStats();
            setInterval(fetchStats, 10000);
            initAutoClickerProtection();
        };

        // ==================== ระบบตรวจจับออโต้คลิก (Auto-Clicker Detection) ====================
        let clickTimestamps = [];
        function initAutoClickerProtection() {
            document.addEventListener('click', function(e) {
                if(!currentUser || currentUser.isBanned) return;
                const now = Date.now();
                clickTimestamps.push(now);
                clickTimestamps = clickTimestamps.filter(t => now - t < 1000);

                if (clickTimestamps.length > 12) {
                    handleAutoClickerDetected();
                }
            }, true);
        }

        async function handleAutoClickerDetected() {
            if (!currentUser || currentUser.isBanned) return;
            currentUser.isBanned = true;
            await saveUserSession();
            triggerAutoClickerBan("ระบบตรวจพบการใช้ออโต้คลิก (Auto-Clicker)! บัญชีของคุณถูกแบนถาวร");
        }

        function triggerAutoClickerBan(reason) {
            document.getElementById('autoclick-ban-reason').innerText = reason;
            document.getElementById('autoclick-ban-modal').classList.remove('hidden');
        }
        // ===================================================================================

        async function fetchStats() {
            try {
                let res = await fetch('/api/stats');
                let data = await res.json();
                if(data.success) {
                    document.getElementById('stat-total-users').innerText = data.totalUsers + ' คน';
                    document.getElementById('stat-online-users').innerText = data.onlineUsers + ' คน';
                }
            } catch(e) {
                console.log("Failed to fetch stats");
            }
        }

        function updateProfileUI() {
            document.getElementById('profile-username').innerText = `@${currentUser.username}`;
            if (currentUser.avatar) document.getElementById('profile-avatar').innerHTML = `<img src="${currentUser.avatar}" class="w-full h-full object-cover">`;
            document.getElementById('profile-score').innerText = `${currentUser.score} PTS`;
            if (document.getElementById('stat-score')) document.getElementById('stat-score').innerText = `${currentUser.score} PTS`;
            if (document.getElementById('setting-username')) document.getElementById('setting-username').value = currentUser.username;
            if (document.getElementById('setting-avatar')) document.getElementById('setting-avatar').value = currentUser.avatar || '';
            if (document.getElementById('setting-language')) document.getElementById('setting-language').value = currentUser.language || 'th';
        }

        async function saveUserSession() {
            localStorage.setItem('current_logged_user', JSON.stringify(currentUser));
            await fetch('/api/update', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(currentUser)
            });
        }

        function switchTab(tabName) {
            document.querySelectorAll('.tab-content').forEach(t => t.classList.add('hidden'));
            document.querySelectorAll('.nav-btn').forEach(b => {
                b.classList.remove('bg-pink-600/30', 'border', 'pink-500/60', 'text-pink-200');
                b.classList.add('hover:bg-white/10', 'text-gray-300');
            });
            let bgIdx = 0;
            if (tabName === 'home') {
                document.getElementById('tab-home').classList.remove('hidden');
                document.getElementById('btn-tab-home').classList.add('bg-pink-600/30', 'border', 'border-pink-500/60', 'text-pink-200');
                bgIdx = 0;
            } else if (tabName === 'activities') {
                document.getElementById('tab-activities').classList.remove('hidden');
                document.getElementById('btn-tab-activities').classList.add('bg-pink-600/30', 'border', 'border-pink-500/60', 'text-pink-200');
                bgIdx = 1;
            } else if (tabName === 'xo') {
                document.getElementById('tab-xo').classList.remove('hidden');
                document.getElementById('btn-tab-xo').classList.add('bg-pink-600/30', 'border', 'border-pink-500/60', 'text-pink-200');
                bgIdx = 2;
            } else if (tabName === 'support') {
                document.getElementById('tab-support').classList.remove('hidden');
                document.getElementById('btn-tab-support').classList.add('bg-pink-600/30', 'border', 'border-pink-500/60', 'text-pink-200');
                bgIdx = 4;
            } else if (tabName === 'stats') {
                document.getElementById('tab-stats').classList.remove('hidden');
                document.getElementById('btn-tab-stats').classList.add('bg-pink-600/30', 'border', 'border-pink-500/60', 'text-pink-200');
                bgIdx = 2;
            } else if (tabName === 'redeem') {
                document.getElementById('tab-redeem').classList.remove('hidden');
                document.getElementById('btn-tab-redeem').classList.add('bg-pink-600/30', 'border', 'border-pink-500/60', 'text-pink-200');
                bgIdx = 3;
            } else if (tabName === 'settings') {
                document.getElementById('tab-settings').classList.remove('hidden');
                document.getElementById('btn-tab-settings').classList.add('bg-pink-600/30', 'border', 'border-pink-500/60', 'text-pink-200');
                bgIdx = 0;
            }
            updateBackground(bgIdx);
        }

        // ==================== ระบบเกม XO ออนไลน์ ====================
        let xoRoomId = null;
        let xoPlayerSymbol = null;
        let xoPollTimer = null;
        let isVoiceActive = false;

        async function createXORoom() {
            let createdDate = new Date(currentUser.createdAt || Date.now());
            let daysOld = (Date.now() - createdDate.getTime()) / (1000 * 60 * 60 * 24);
            if (daysOld < 20) {
                alert(`⚠️ บัญชีของคุณมีอายุเพียง ${Math.floor(daysOld)} วัน ไม่สามารถสร้างห้องได้ (ระบบกำหนดต้องมีอายุบัญชีเกิน 20 วันขึ้นไป แต่ยังสามารถเข้าไปจอยห้องคนอื่นได้)`);
                return;
            }

            let res = await fetch('/api/xo/create', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ username: currentUser.username })
            });
            let data = await res.json();
            if(data.success) {
                xoRoomId = data.roomId;
                xoPlayerSymbol = 'X';
                document.getElementById('btn-close-room').classList.remove('hidden');
                enterXOBoard();
            }
        }

        async function joinXORoom(specificId = null) {
            let inputId = specificId || document.getElementById('xo-join-id').value.trim();
            if(!inputId) { alert('⚠️ กรุณากรอก ROOM ID หรือเลือกห้องจากรายการ'); return; }

            let res = await fetch('/api/xo/join', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ roomId: inputId, username: currentUser.username })
            });
            let data = await res.json();
            if(!data.success) {
                alert('⚠️ ' + data.message);
                return;
            }
            xoRoomId = inputId;
            xoPlayerSymbol = 'O';
            document.getElementById('btn-close-room').classList.add('hidden');
            document.getElementById('room-list-modal').classList.add('hidden');
            enterXOBoard();
        }

        async function closeXORoom() {
            if(!xoRoomId || xoPlayerSymbol !== 'X') return;
            if(!confirm("คุณต้องการปิดห้องนี้ใช่หรือไม่? ผู้เล่นทั้งหมดจะถูกเตะออก")) return;

            await fetch('/api/xo/close', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ roomId: xoRoomId })
            });
            leaveXORoom();
            alert("🔒 ปิดห้องเรียบร้อยแล้ว");
        }

        async function openRoomListModal() {
            document.getElementById('room-list-modal').classList.remove('hidden');
            await fetchRoomList();
        }

        async function fetchRoomList() {
            try {
                let res = await fetch('/api/xo/rooms');
                let data = await res.json();
                let container = document.getElementById('room-list-container');
                container.innerHTML = '';
                if(!data.success || data.rooms.length === 0) {
                    container.innerHTML = '<div class="text-center text-xs text-gray-400 py-4">ยังไม่มีห้องที่เปิดอยู่ในขณะนี้</div>';
                    return;
                }
                data.rooms.forEach(room => {
                    let count = room.guest ? '2/2' : '1/2';
                    let div = document.createElement('div');
                    div.className = 'bg-black/60 border border-pink-500/30 p-3 rounded-xl flex justify-between items-center';
                    div.innerHTML = `
                        <div>
                            <div class="text-xs font-bold text-pink-300">ห้อง: ${room.id} (โฮสต์: @${room.host})</div>
                            <div class="text-[10px] text-gray-400">สถานะคนในห้อง: <span class="text-yellow-400 font-bold">${count}</span></div>
                        </div>
                        <button onclick="joinXORoom('${room.id}')" class="bg-pink-600 hover:bg-pink-500 text-white font-bold px-3 py-1.5 rounded-lg text-xs transition">เข้าร่วม</button>
                    `;
                    container.appendChild(div);
                });
            } catch(e) {
                console.log("Error fetching rooms");
            }
        }

        function enterXOBoard() {
            document.getElementById('xo-lobby').classList.add('hidden');
            document.getElementById('xo-game-board-panel').classList.remove('hidden');
            document.getElementById('xo-current-room-id').innerText = xoRoomId;

            if(xoPollTimer) clearInterval(xoPollTimer);
            xoPollTimer = setInterval(pollXOState, 1500);
            pollXOState();
        }

        async function pollXOState() {
            if(!xoRoomId) return;
            try {
                let res = await fetch(`/api/xo/state?roomId=${xoRoomId}`);
                let data = await res.json();
                
                if(!data.success || data.closed) {
                    clearInterval(xoPollTimer);
                    if(isVoiceActive) toggleVoiceChat();
                    xoRoomId = null;
                    xoPlayerSymbol = null;
                    document.getElementById('xo-game-board-panel').classList.add('hidden');
                    document.getElementById('xo-lobby').classList.remove('hidden');
                    alert("⚠️ ห้องนี้โดนปิดแล้ว");
                    return;
                }

                const room = data.room;

                document.getElementById('xo-host-name').innerText = room.host || '-';
                let hostPing = Math.floor(Math.random() * 25) + 15;
                document.getElementById('xo-host-ping').innerText = hostPing + ' ms';

                if (room.guest) {
                    document.getElementById('xo-guest-name').innerText = room.guest;
                    let guestPing = Math.floor(Math.random() * 30) + 20;
                    document.getElementById('xo-guest-ping').innerText = guestPing + ' ms';
                    document.getElementById('xo-guest-ping').className = "text-green-400 font-mono font-bold";
                    document.getElementById('xo-guest-signal').innerText = "📶 ดีมาก";
                } else {
                    document.getElementById('xo-guest-name').innerText = "รอผู้เล่น... (1/2)";
                    document.getElementById('xo-guest-ping').innerText = "-- ms";
                    document.getElementById('xo-guest-ping').className = "text-gray-400 font-mono font-bold";
                    document.getElementById('xo-guest-signal').innerText = "📶 --";
                }

                for(let i=0; i<9; i++) {
                    let btn = document.getElementById(`xo-cell-${i}`);
                    btn.innerText = room.board[i];
                    if(room.board[i] === 'X') btn.className = "h-24 bg-black/80 border-2 border-pink-500/40 rounded-2xl text-4xl font-extrabold flex items-center justify-center text-pink-400";
                    else if(room.board[i] === 'O') btn.className = "h-24 bg-black/80 border-2 border-purple-500/40 rounded-2xl text-4xl font-extrabold flex items-center justify-center text-purple-400";
                    else btn.className = "h-24 bg-black/80 border-2 border-pink-500/40 rounded-2xl text-4xl font-extrabold flex items-center justify-center hover:bg-pink-950/40 transition";
                }

                let statusEl = document.getElementById('xo-turn-status');
                if(room.status === 'waiting') {
                    statusEl.innerText = `⏳ กำลังรอผู้เล่นอีกคน (1/2) เข้ามาจอย...`;
                } else if(room.status === 'playing') {
                    if(room.turn === xoPlayerSymbol) {
                        statusEl.innerText = `✨ ตาของคุณเล่นแล้ว! (สัญลักษณ์ ${xoPlayerSymbol})`;
                        statusEl.className = "text-xs font-bold text-green-400 animate-pulse";
                    } else {
                        statusEl.innerText = `⏳ ตาของคู่แข่งกำลังคิด... (สัญลักษณ์ ${xoPlayerSymbol})`;
                        statusEl.className = "text-xs font-bold text-yellow-300";
                    }
                } else if(room.status === 'finished') {
                    if(room.winner === 'draw') {
                        statusEl.innerText = `🤝 เสมอกัน! กำลังรีเซ็ตเกมใหม่...`;
                        statusEl.className = "text-xs font-bold text-blue-400 animate-bounce";
                    } else {
                        clearInterval(xoPollTimer);
                        if(room.winner === xoPlayerSymbol) {
                            statusEl.innerText = `🎉 คุณชนะแล้ว! ได้รับ +20 แต้ม!`;
                            statusEl.className = "text-xs font-bold text-green-400";
                            currentUser.score += 20;
                        } else {
                            statusEl.innerText = `❌ คุณแพ้แล้ว! ได้รับ +5 แต้มปลอบใจ`;
                            statusEl.className = "text-xs font-bold text-red-400";
                            currentUser.score += 5;
                        }
                        saveUserSession(); updateProfileUI();
                    }
                }

                let chatBox = document.getElementById('room-chat-box');
                chatBox.innerHTML = '';
                if(room.chats && room.chats.length > 0) {
                    room.chats.forEach(c => {
                        let msgDiv = document.createElement('div');
                        msgDiv.innerHTML = `<span class="text-pink-300 font-bold">@${c.sender}:</span> <span class="text-gray-200">${c.message}</span>`;
                        chatBox.appendChild(msgDiv);
                    });
                    chatBox.scrollTop = chatBox.scrollHeight;
                }
            } catch(e) {
                console.log("XO State Error");
            }
        }

        async function makeXOMove(idx) {
            if(!xoRoomId || !xoPlayerSymbol) return;
            let res = await fetch('/api/xo/move', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ roomId: xoRoomId, playerSymbol: xoPlayerSymbol, index: idx })
            });
            let data = await res.json();
            if(data.success) {
                pollXOState();
            } else if(data.message) {
                alert('⚠️ ' + data.message);
            }
        }

        async function sendRoomChat() {
            let input = document.getElementById('room-chat-input');
            let msg = input.value.trim();
            if(!msg || !xoRoomId) return;

            let res = await fetch('/api/xo/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ roomId: xoRoomId, sender: currentUser.username, message: msg })
            });
            let data = await res.json();
            if(data.success) {
                input.value = '';
                pollXOState();
            } else if(data.banned) {
                currentUser.isBanned = true;
                saveUserSession();
                triggerAutoClickerBan("คุณใช้คำหยาบคายซ้ำเป็นครั้งที่ 2! ระบบได้ทำการแบนบัญชีของคุณ 1 วันเรียบร้อยแล้ว");
            } else if(data.warning) {
                currentUser.badWordWarnings = 1;
                alert("⚠️ คำเตือน: ระบบตรวจพบการใช้คำไม่เหมาะสม! หากคุณพิมพ์คำหยาบซ้ำอีกครั้ง บัญชีจะถูกแบนทันที 1 วัน");
            }
        }

        // ==================== ระบบไมค์ Real-time (WebRTC) ====================
        let localStream = null;
        let peerConnection = null;
        let remoteAudio = new Audio();
        remoteAudio.autoplay = true;

        const servers = {
            iceServers: [
                { urls: 'stun:stun.l.google.com:19302' },
                { urls: 'stun:stun1.l.google.com:19302' }
            ]
        };

        async function toggleVoiceChat() {
            let btn = document.getElementById('mic-toggle-btn');
            
            if (!isVoiceActive) {
                try {
                    localStream = await navigator.mediaDevices.getUserMedia({ audio: true, video: false });
                    isVoiceActive = true;
                    
                    btn.className = "bg-green-600 hover:bg-green-500 text-white px-3 py-1 rounded-xl text-[11px] transition animate-pulse";
                    btn.innerText = "🎙️ ปิดไมค์ (กำลังพูดคุย)";

                    setupWebRTCConnection();
                } catch (err) {
                    alert("⚠️ ไม่สามารถเข้าถึงไมโครโฟนได้ กรุณาตรวจสอบการอนุญาตบนเบราว์เซอร์");
                    console.error(err);
                }
            } else {
                if (localStream) {
                    localStream.getTracks().forEach(track => track.stop());
                }
                if (peerConnection) {
                    peerConnection.close();
                    peerConnection = null;
                }
                isVoiceActive = false;
                btn.className = "bg-pink-600 hover:bg-pink-500 text-white px-3 py-1 rounded-xl text-[11px] transition";
                btn.innerText = "🎙️ เปิดไมค์พูดคุย (ปิดอยู่)";
            }
        }

        async function setupWebRTCConnection() {
            peerConnection = new RTCPeerConnection(servers);

            localStream.getTracks().forEach(track => {
                peerConnection.addTrack(track, localStream);
            });

            peerConnection.ontrack = (event) => {
                remoteAudio.srcObject = event.streams[0];
            };

            peerConnection.onicecandidate = (event) => {
                if (event.candidate) {
                    sendSignal({ type: 'candidate', candidate: event.candidate });
                }
            };

            if (xoPlayerSymbol === 'X') {
                let offer = await peerConnection.createOffer();
                await peerConnection.setLocalDescription(offer);
                sendSignal({ type: 'offer', sdp: offer });
            }

            setInterval(pollSignaling, 2000);
        }

        async function sendSignal(signalData) {
            if (!xoRoomId) return;
            await fetch('/api/xo/signal', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ roomId: xoRoomId, senderSymbol: xoPlayerSymbol, signal: signalData })
            });
        }

        async function pollSignaling() {
            if (!isVoiceActive || !xoRoomId || !peerConnection) return;
            try {
                let res = await fetch(`/api/xo/get-signal?roomId=${xoRoomId}&symbol=${xoPlayerSymbol}`);
                let data = await res.json();
                if (data.success && data.signal) {
                    let signal = data.signal;
                    if (signal.type === 'offer' && xoPlayerSymbol === 'O') {
                        await peerConnection.setRemoteDescription(new RTCSessionDescription(signal.sdp));
                        let answer = await peerConnection.createAnswer();
                        await peerConnection.setLocalDescription(answer);
                        sendSignal({ type: 'answer', sdp: answer });
                    } else if (signal.type === 'answer' && xoPlayerSymbol === 'X') {
                        await peerConnection.setRemoteDescription(new RTCSessionDescription(signal.sdp));
                    } else if (signal.type === 'candidate') {
                        await peerConnection.addIceCandidate(new RTCIceCandidate(signal.candidate));
                    }
                }
            } catch (e) {
                console.log("Signaling sync error");
            }
        }

        function leaveXORoom() {
            if(xoPollTimer) clearInterval(xoPollTimer);
            if(isVoiceActive) toggleVoiceChat();
            xoRoomId = null;
            xoPlayerSymbol = null;
            document.getElementById('xo-game-board-panel').classList.add('hidden');
            document.getElementById('xo-lobby').classList.remove('hidden');
        }

        function redeemTime(timeStr, cost) {
            if (currentUser.score < cost) {
                alert(`⚠️ แต้มของคุณไม่พอ! ต้องการ ${cost} PTS (คุณมี ${currentUser.score} PTS)`);
                return;
            }

            currentUser.score -= cost;
            saveUserSession();
            updateProfileUI();

            const redeemMessage = `[แจ้งแลกรางวัล ZENOPHONE]\\n- ชื่อผู้ใช้: @${currentUser.username}\\n- อีเมล: ${currentUser.email}\\n- แต้มที่ใช้แลก: ${cost} PTS\\n- เวลาที่รับแลก: ${new Date().toLocaleString('th-TH')}\\n- แพ็กเกจเวลา: ${timeStr}\\n- วันที่สร้างบัญชี: ${currentUser.createdAt}`;
            
            const encodedText = encodeURIComponent(redeemMessage);
            const customLink = `https://example.com/claim?data=${encodedText}`;

            document.getElementById('redeem-link-container').classList.remove('hidden');
            document.getElementById('redeem-url-output').value = customLink;
            document.getElementById('redeem-text-output').value = redeemMessage;
            
            alert(`🎉 แลกรับ ${timeStr} สำเร็จ! สร้างลิงก์สำหรับส่งข้อมูลเรียบร้อยแล้ว`);
        }

        function copyRedeemLink() {
            const input = document.getElementById('redeem-url-output');
            input.select();
            document.execCommand('copy');
            alert('📋 คัดลอกลิงก์สำเร็จ!');
        }

        function copyRedeemText() {
            const textarea = document.getElementById('redeem-text-output');
            textarea.select();
            document.execCommand('copy');
            alert('📋 คัดลอกข้อความรายละเอียดสำเร็จ!');
        }

        function openCheckinModal() {
            document.getElementById('checkin-modal').classList.remove('hidden');
            const now = Date.now();
            const oneDay = 24 * 60 * 60 * 1000;
            const diff = now - currentUser.lastCheckinTime;
            const btn = document.getElementById('btn-do-checkin');
            const msg = document.getElementById('checkin-status-msg');
            document.getElementById('current-checkin-level').innerText = `ด่านที่ ${currentUser.checkinDay} / 120`;
            if (currentUser.lastCheckinTime > 0 && diff < oneDay) {
                btn.disabled = true; msg.innerText = `⏳ เช็คอินด่านนี้ไปแล้ว กรุณารอรีเซ็ต 24 ชม.`;
            } else {
                btn.disabled = false; msg.innerText = `✨ พร้อมเช็คอินด่านที่ ${currentUser.checkinDay}!`;
            }
        }
        function doCheckin() {
            currentUser.score += 20;
            currentUser.lastCheckinTime = Date.now();
            currentUser.checkinDay = currentUser.checkinDay >= 120 ? 1 : currentUser.checkinDay + 1;
            saveUserSession(); updateProfileUI(); openCheckinModal();
            alert('🎉 เช็คอินสำเร็จ +20 แต้ม');
        }

        const allTrollQuestions = [];
        const templatesQ = [
            "ถ้าคุณวิ่งแซงคนที่ {n} ของการแข่งขัน คุณจะได้ที่เท่าไหร่?",
            "ปลาอะไรเอ่ยว่ายน้ำไม่เป็นเพราะว่ายวนในกะทะตัวที่ {n}?",
            "ทำไมเวลาตื่นนอนตอนเช้า ตาถึงมองไม่เห็นอะไรเลย (คำถามชุดที่ {n})?",
            "อะไรเอ่ย ยิ่งตัดยิ่งยาว ยิ่งดึงยิ่งสั้น แบบฉบับข้อที่ {n}?",
            "ถ้าแมวมี 9 ชีวิต แล้วหมาป่าพเนจรจะมีกี่ชีวิตในข้อ {n}?"
        ];
        for (let i = 1; i <= 200; i++) {
            allTrollQuestions.push({
                id: i,
                q: `[ข้อที่ ${i}] ${templatesQ[(i - 1) % templatesQ.length].replace('{n}', i)}`,
                options: ["ที่ 1 / ถูกต้อง", "ที่ 2 / ผิดเพี้ยน", "ที่ 3 / มั่วซั่ว", "วิ่งจนสติหลุดไปแล้ว"],
                correct: (i % 4)
            });
        }

        function openTrollQuiz() {
            document.getElementById('troll-modal').classList.remove('hidden');
            const todayStr = new Date().toDateString();
            if (currentUser.lastQuizDate !== todayStr) {
                currentUser.lastQuizDate = todayStr;
                currentUser.answeredQuestions = [];
                saveUserSession();
            }
            loadNextTrollQuestion();
        }

        function loadNextTrollQuestion() {
            const available = allTrollQuestions.filter(q => !currentUser.answeredQuestions.includes(q.id));
            const container = document.getElementById('quiz-options');
            const qBox = document.getElementById('quiz-question');
            const counter = document.getElementById('quiz-counter');
            const res = document.getElementById('quiz-result');

            if (available.length === 0) {
                counter.innerText = "ครบ 200 ข้อแล้ว!";
                qBox.innerText = "🌟 คุณตอบคำถามสุดปั่นครบทั้ง 200 ข้อของวันนี้แล้ว! กรุณากลับมาใหม่ในวันพรุ่งนี้เพื่อรับความปั่นชุดใหม่!";
                container.innerHTML = '';
                res.classList.add('hidden');
                return;
            }

            const currentQ = available[0];
            counter.innerText = `ตอบไปแล้ว ${currentUser.answeredQuestions.length} / 200 ข้อ`;
            qBox.innerText = currentQ.q;
            container.innerHTML = '';
            res.classList.add('hidden');

            currentQ.options.forEach((opt, idx) => {
                const btn = document.createElement('button');
                btn.className = 'w-full bg-black/50 hover:bg-pink-900/40 border border-pink-500/40 text-gray-200 py-2.5 px-4 rounded-xl text-xs text-left transition';
                btn.innerText = opt;
                btn.onclick = () => {
                    currentUser.answeredQuestions.push(currentQ.id);
                    res.classList.remove('hidden');
                    if (idx === currentQ.correct) {
                        currentUser.score += 5;
                        res.className = 'mt-2 text-center text-sm font-bold text-green-400';
                        res.innerText = `🎉 ถูกต้อง! +5 แต้ม`;
                    } else {
                        if (currentUser.score > 0) currentUser.score = Math.max(0, currentUser.score - 5);
                        res.className = 'mt-2 text-center text-sm font-bold text-red-400';
                        res.innerText = `❌ ผิด! -5 แต้ม`;
                    }
                    saveUserSession(); updateProfileUI();
                    setTimeout(loadNextTrollQuestion, 1500);
                };
                container.appendChild(btn);
            });
        }

        function openItemSearch() {
            document.getElementById('search-modal').classList.remove('hidden');
            document.getElementById('search-result').innerText = "";
        }
        function pickSearchBox() {
            const rand = Math.random();
            const res = document.getElementById('search-result');
            if (rand < 0.4) {
                const reward = 10;
                currentUser.score += reward;
                res.className = "text-sm font-bold text-green-400";
                res.innerText = `🎉 เจอสมบัติลับ! ได้รับ +${reward} แต้ม!`;
            } else if (rand < 0.7) {
                currentUser.score = Math.max(0, currentUser.score - 10);
                res.className = "text-sm font-bold text-red-400";
                res.innerText = `⚠️ 🪤 อ๊าก! เจอเข้ากับกับดัก โดนลด -10 แต้ม!`;
            } else {
                res.className = "text-sm font-bold text-yellow-400";
                res.innerText = `😅 กล่องนี้ว่างเปล่า ไม่มีอะไรเลย!`;
            }
            saveUserSession(); updateProfileUI();
        }

        function openGachaModal() {
            document.getElementById('gacha-modal').classList.remove('hidden');
            resetGachaView();
        }
        function closeGachaModal() {
            document.getElementById('gacha-modal').classList.add('hidden');
        }
        function resetGachaView() {
            document.getElementById('gacha-menu').classList.remove('hidden');
            document.getElementById('gacha-animation').classList.add('hidden');
            document.getElementById('brutal-gif-overlay').classList.add('hidden');
            document.getElementById('gacha-result-view').classList.add('hidden');
        }

        function doGacha(rounds) {
            const cost = rounds === 1 ? 5 : 20;
            if (currentUser.score < cost) { alert(`⚠️ แต้มไม่พอ ต้องการ ${cost} PTS`); return; }
            currentUser.score -= cost;
            saveUserSession(); updateProfileUI();

            document.getElementById('gacha-menu').classList.add('hidden');
            document.getElementById('gacha-animation').classList.remove('hidden');

            setTimeout(() => {
                let totalEarned = 0, goldCount = 0, brutalCount = 0, normalCount = 0, penaltyCount = 0, saltCount = 0;
                
                for (let i = 0; i < rounds; i++) {
                    const r = Math.random() * 100;
                    if (r < 1) {
                        totalEarned += 300;
                        brutalCount++;
                    } else if (r < (1 + 5)) {
                        totalEarned += 40;
                        goldCount++;
                    } else if (r < (1 + 5 + 52)) {
                        totalEarned += 10;
                        normalCount++;
                    } else if (r < (1 + 5 + 52 + 50)) {
                        totalEarned -= 10;
                        penaltyCount++;
                    } else {
                        saltCount++;
                    }
                }
                
                currentUser.score = Math.max(0, currentUser.score + totalEarned);
                saveUserSession(); updateProfileUI();

                const textDiv = document.getElementById('gacha-result-text');
                const goldContainer = document.getElementById('gacha-gif-gold-container');
                if (goldCount > 0) goldContainer.classList.remove('hidden');
                else goldContainer.classList.add('hidden');

                textDiv.innerHTML = `🌟 ผลการสุ่ม (${rounds} รอบ):<br>
                    - ⚡ การ์ดระบบโหด (+300): ${brutalCount} ใบ<br>
                    - ✨ การ์ดทอง (+40): ${goldCount} ใบ<br>
                    - 🃏 การ์ดปกติ (+10): ${normalCount} ใบ<br>
                    - 💀 การ์ดลดแต้ม (-10): ${penaltyCount} ใบ<br>
                    - 🧂 เกลือ (0): ${saltCount} ใบ<br>
                    แต้มสุทธิที่ได้รับ: <span class="${totalEarned >= 0 ? 'text-pink-400' : 'text-red-400'} font-extrabold">${totalEarned >= 0 ? '+' + totalEarned : totalEarned} PTS</span>`;

                document.getElementById('gacha-animation').classList.add('hidden');

                if (brutalCount > 0) {
                    const brutalOverlay = document.getElementById('brutal-gif-overlay');
                    brutalOverlay.classList.remove('hidden');
                    setTimeout(() => {
                        brutalOverlay.classList.add('hidden');
                        document.getElementById('gacha-result-view').classList.remove('hidden');
                    }, 15000);
                } else {
                    document.getElementById('gacha-result-view').classList.remove('hidden');
                }

            }, 3500);
        }

        function saveProfileSettings() {
            const name = document.getElementById('setting-username').value.trim();
            const avatar = document.getElementById('setting-avatar').value.trim();
            const lang = document.getElementById('setting-language').value;
            if (!name) return;
            currentUser.username = name;
            if (avatar) currentUser.avatar = avatar;
            currentUser.language = lang;
            saveUserSession(); 
            updateProfileUI();
            applyLanguage(lang);
            alert('✨ บันทึกสำเร็จ / Saved / 保存しました!');
        }

        function logout() {
            localStorage.removeItem('current_logged_user');
            window.location.href = 'index.html';
        }
    </script>
</body>
</html>
"""

with open("index.html", "w", encoding="utf-8") as f:
    f.write(index_content)

with open("main.html", "w", encoding="utf-8") as f:
    f.write(main_content)

def check_xo_winner(board):
    lines = [
        [0, 1, 2], [3, 4, 5], [6, 7, 8], # แนวนอน
        [0, 3, 6], [1, 4, 7], [2, 5, 8], # แนวตั้ง
        [0, 4, 8], [2, 4, 6]             # แนวทแยง
    ]
    for a, b, c in lines:
        if board[a] and board[a] == board[b] == board[c]:
            return board[a]
    if all(cell != "" for cell in board):
        return "draw"
    return None

class MyHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        client_ip = self.client_address[0]
        db = load_database()
        db.setdefault("online_ips", {})
        db["online_ips"][client_ip] = time.time()
        
        current_time = time.time()
        db["online_ips"] = {ip: t for ip, t in db["online_ips"].items() if current_time - t < 60}
        save_database(db)

        parsed_url = urllib.parse.urlparse(self.path)

        if parsed_url.path == '/api/stats':
            self.send_response(200)
            self.send_header("Content-type", "application/json; charset=utf-8")
            self.end_headers()
            stats_response = {
                "success": True,
                "totalUsers": len(db.get("users", [])),
                "onlineUsers": max(1, len(db.get("online_ips", {})))
            }
            self.wfile.write(json.dumps(stats_response, ensure_ascii=False).encode('utf-8'))
            return

        elif parsed_url.path == '/api/xo/rooms':
            self.send_response(200)
            self.send_header("Content-type", "application/json; charset=utf-8")
            self.end_headers()
            rooms_list = [{"id": r_id, "host": r["host"], "guest": r["guest"]} for r_id, r in XO_ROOMS.items() if r["status"] != "closed"]
            self.wfile.write(json.dumps({"success": True, "rooms": rooms_list}, ensure_ascii=False).encode('utf-8'))
            return

        elif parsed_url.path == '/api/xo/state':
            query = urllib.parse.parse_qs(parsed_url.query)
            room_id = query.get('roomId', [''])[0]
            self.send_response(200)
            self.send_header("Content-type", "application/json; charset=utf-8")
            self.end_headers()
            
            if room_id in XO_ROOMS:
                room = XO_ROOMS[room_id]
                if room.get("status") == "closed":
                    self.wfile.write(json.dumps({"success": True, "closed": True}, ensure_ascii=False).encode('utf-8'))
                    return

                if room.get("winner") == "draw":
                    room["board"] = ["", "", "", "", "", "", "", "", ""]
                    room["status"] = "playing"
                    room["winner"] = None
                    room["turn"] = "X"

                self.wfile.write(json.dumps({"success": True, "room": room}, ensure_ascii=False).encode('utf-8'))
            else:
                self.wfile.write(json.dumps({"success": True, "closed": True}, ensure_ascii=False).encode('utf-8'))
            return

        elif parsed_url.path == '/api/xo/get-signal':
            query = urllib.parse.parse_qs(parsed_url.query)
            room_id = query.get('roomId', [''])[0]
            my_symbol = query.get('symbol', [''])[0]

            signal_to_return = None
            if room_id in XO_ROOMS:
                room = XO_ROOMS[room_id]
                if my_symbol == 'X':
                    signal_to_return = room.get('host_signal')
                    room['host_signal'] = None
                else:
                    signal_to_return = room.get('guest_signal')
                    room['guest_signal'] = None

            self.send_response(200)
            self.send_header("Content-type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps({"success": True, "signal": signal_to_return}, ensure_ascii=False).encode('utf-8'))
            return

        super().do_GET()

    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)
        try:
            data = json.loads(post_data.decode('utf-8'))
        except:
            data = {}

        db = load_database()
        users = db.setdefault("users", [])

        if self.path == '/api/register':
            email = data.get('email', '').strip().lower()
            if any(u.get('email', '').strip().lower() == email for u in users):
                response = {"success": False, "message": "อีเมลนี้ถูกใช้งานแล้ว"}
            else:
                new_user = {
                    "username": data.get('username', '').strip(),
                    "email": email,
                    "pass": data.get('pass', ''),
                    "avatar": data.get('avatar', ''),
                    "language": "th",
                    "score": 0,
                    "playtime": 0,
                    "checkinDay": 1,
                    "lastCheckinTime": 0,
                    "createdAt": time.strftime('%Y-%m-%d %H:%M:%S'),
                    "answeredQuestions": [],
                    "lastQuizDate": "",
                    "isBanned": False,
                    "badWordWarnings": 0
                }
                users.append(new_user)
                save_database(db)
                response = {"success": True, "user": new_user}

            self.send_response(200)
            self.send_header("Content-type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps(response, ensure_ascii=False).encode('utf-8'))

        elif self.path == '/api/login':
            email = data.get('email', '').strip().lower()
            password = data.get('pass', '')
            found_user = None
            for u in users:
                if u.get('email', '').strip().lower() == email and u.get('pass', '') == password:
                    found_user = u
                    break
            
            if found_user:
                if found_user.get('isBanned', False):
                    response = {"success": False, "message": "บัญชีนี้ถูกแบนเนื่องจากทำผิดกฎระบบ"}
                else:
                    response = {"success": True, "user": found_user}
            else:
                response = {"success": False, "message": "อีเมลหรือรหัสผ่านไม่ถูกต้อง"}

            self.send_response(200)
            self.send_header("Content-type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps(response, ensure_ascii=False).encode('utf-8'))

        elif self.path == '/api/forgot-password':
            email = data.get('email', '').strip().lower()
            new_pass = data.get('newPass', '')
            found = False
            for u in users:
                if u.get('email', '').strip().lower() == email:
                    u['pass'] = new_pass
                    found = True
                    break
            
            if found:
                save_database(db)
                response = {"success": True, "message": "เปลี่ยนรหัสผ่านสำเร็จ! กรุณาเข้าสู่ระบบด้วยรหัสผ่านใหม่"}
            else:
                response = {"success": False, "message": "ไม่พบอีเมลนี้ในระบบ กรุณาตรวจสอบอีกครั้ง"}

            self.send_response(200)
            self.send_header("Content-type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps(response, ensure_ascii=False).encode('utf-8'))

        # ==================== XO GAME API ====================
        elif self.path == '/api/xo/create':
            room_id = ''.join(random.choices(string.digits, k=6))
            XO_ROOMS[room_id] = {
                "id": room_id,
                "host": data.get('username'),
                "guest": None,
                "board": ["", "", "", "", "", "", "", "", ""],
                "turn": "X",
                "status": "waiting",
                "winner": None,
                "chats": [],
                "host_signal": None,
                "guest_signal": None
            }
            response = {"success": True, "roomId": room_id}
            self.send_response(200)
            self.send_header("Content-type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps(response, ensure_ascii=False).encode('utf-8'))

        elif self.path == '/api/xo/join':
            room_id = data.get('roomId')
            if room_id in XO_ROOMS:
                room = XO_ROOMS[room_id]
                if room['status'] == 'waiting':
                    room['guest'] = data.get('username')
                    room['status'] = 'playing'
                    response = {"success": True}
                else:
                    response = {"success": False, "message": "ห้องนี้เต็มแล้วหรือกำลังเล่นอยู่"}
            else:
                response = {"success": False, "message": "ไม่พบ ROOM ID นี้"}

            self.send_response(200)
            self.send_header("Content-type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps(response, ensure_ascii=False).encode('utf-8'))

        elif self.path == '/api/xo/close':
            room_id = data.get('roomId')
            if room_id in XO_ROOMS:
                XO_ROOMS[room_id]['status'] = 'closed'
            response = {"success": True}
            self.send_response(200)
            self.send_header("Content-type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps(response, ensure_ascii=False).encode('utf-8'))

        elif self.path == '/api/xo/signal':
            room_id = data.get('roomId')
            sender_symbol = data.get('senderSymbol')
            signal_data = data.get('signal')

            if room_id in XO_ROOMS:
                room = XO_ROOMS[room_id]
                if sender_symbol == 'X':
                    room['guest_signal'] = signal_data
                else:
                    room['host_signal'] = signal_data
                response = {"success": True}
            else:
                response = {"success": False, "message": "ไม่พบห้อง"}

            self.send_response(200)
            self.send_header("Content-type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps(response, ensure_ascii=False).encode('utf-8'))

        elif self.path == '/api/xo/chat':
            room_id = data.get('roomId')
            sender = data.get('sender')
            message = data.get('message', '')

            has_bad_word = any(bw in message for bw in BAD_WORDS)
            if has_bad_word:
                target_user = None
                for u in users:
                    if u.get('username') == sender:
                        target_user = u
                        break
                
                if target_user:
                    warnings = target_user.get('badWordWarnings', 0)
                    if warnings == 0:
                        target_user['badWordWarnings'] = 1
                        save_database(db)
                        response = {"success": False, "warning": True, "message": "เตือนครั้งที่ 1: ห้ามใช้คำหยาบ"}
                    else:
                        target_user['isBanned'] = True
                        save_database(db)
                        response = {"success": False, "banned": True, "message": "แบนบัญชี 1 วันเนื่องจากใช้คำหยาบซ้ำ"}
                else:
                    response = {"success": False, "warning": True}
            else:
                if room_id in XO_ROOMS:
                    XO_ROOMS[room_id]["chats"].append({"sender": sender, "message": message})
                    response = {"success": True}
                else:
                    response = {"success": False, "message": "ไม่พบห้อง"}

            self.send_response(200)
            self.send_header("Content-type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps(response, ensure_ascii=False).encode('utf-8'))

        elif self.path == '/api/xo/move':
            room_id = data.get('roomId')
            player_symbol = data.get('playerSymbol')
            idx = data.get('index')

            if room_id in XO_ROOMS:
                room = XO_ROOMS[room_id]
                if room['status'] == 'playing' and room['turn'] == player_symbol:
                    if room['board'][idx] == "":
                        room['board'][idx] = player_symbol
                        winner = check_xo_winner(room['board'])
                        if winner:
                            room['status'] = 'finished'
                            room['winner'] = winner
                        else:
                            room['turn'] = 'O' if player_symbol == 'X' else 'X'
                        response = {"success": True}
                    else:
                        response = {"success": False, "message": "ช่องนี้มีคนกาแล้ว"}
                else:
                    response = {"success": False, "message": "ยังไม่ถึงตาคุณ หรือเกมสิ้นสุดแล้ว"}
            else:
                response = {"success": False, "message": "ไม่พบห้อง"}

            self.send_response(200)
            self.send_header("Content-type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps(response, ensure_ascii=False).encode('utf-8'))

        elif self.path == '/api/update':
            email = data.get('email', '').strip().lower()
            updated = False
            for i, u in enumerate(users):
                if u.get('email', '').strip().lower() == email:
                    users[i] = data
                    save_database(db)
                    updated = True
                    break
            if not updated:
                users.append(data)
                save_database(db)
                
            response = {"success": True}
            self.send_response(200)
            self.send_header("Content-type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps(response).encode('utf-8'))

if __name__ == "__main__":
    with socketserver.TCPServer(("", PORT), MyHandler) as httpd:
        print(f"🚀 Server running on http://localhost:{PORT}")
        httpd.serve_forever()
