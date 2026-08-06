import http.server
import socketserver
import os

PORT = 8080
Directory = "."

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

    <!-- โหลดเข้าสู่ระบบ 10 วินาที -->
    <div id="success-overlay" class="fixed inset-0 z-50 bg-black flex flex-col items-center justify-center hidden opacity-0 transition-opacity duration-700">
        <img src="https://static.zerochan.net/Chou.Kaguya-hime.full.4658215.jpg" class="absolute inset-0 w-full h-full object-cover hidden md:block" alt="Desktop">
        <img src="https://static.zerochan.net/Chou.Kaguya-hime.full.4655768.jpg" class="absolute inset-0 w-full h-full object-cover block md:hidden" alt="Mobile">
        <div class="absolute inset-0 bg-black/70"></div>
        <div class="absolute top-10 z-20 text-center px-4">
            <h2 id="welcome-user-text" class="text-2xl font-extrabold neon-text">ยินดีต้อนรับ</h2>
            <p class="text-xs text-pink-300 mt-2">กำลังโหลดเข้าสู่หน้าหลัก (<span id="countdown-timer">10</span> วินาที)...</p>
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
        function handleRegister(e) {
            e.preventDefault();
            const username = document.getElementById('reg-username').value;
            const email = document.getElementById('reg-email').value;
            const pass = document.getElementById('reg-password').value;
            let users = JSON.parse(localStorage.getItem('portal_users')) || [];
            if (users.find(u => u.email === email)) { alert('⚠️ อีเมลนี้ถูกใช้แล้ว'); return; }
            
            const nowStr = new Date().toLocaleString('th-TH', { dateStyle: 'full', timeStyle: 'medium' });
            const newUser = { 
                username, 
                email, 
                pass, 
                avatar: defaultAvatar, 
                score: 0, 
                sessionStart: Date.now(), 
                totalPlaytimeSec: 0, 
                checkinDay: 1, 
                lastCheckinTime: 0,
                createdAt: nowStr,
                answeredQuestions: [],
                lastQuizDate: ""
            };
            users.push(newUser);
            localStorage.setItem('portal_users', JSON.stringify(users));
            localStorage.setItem('current_logged_user', JSON.stringify(newUser));
            triggerSuccess(newUser.username, newUser.avatar);
        }
        function handleLoginSubmit(e) {
            e.preventDefault();
            const email = document.getElementById('login-email').value;
            const pass = document.getElementById('login-password').value;
            let users = JSON.parse(localStorage.getItem('portal_users')) || [];
            const user = users.find(u => u.email === email && u.pass === pass);
            if (!user) { alert('⚠️ อีเมลหรือรหัสผ่านไม่ถูกต้อง'); return; }
            if (user.score === undefined) user.score = 0;
            if (!user.createdAt) user.createdAt = new Date().toLocaleString('th-TH');
            if (!user.answeredQuestions) user.answeredQuestions = [];
            user.sessionStart = Date.now();
            localStorage.setItem('current_logged_user', JSON.stringify(user));
            triggerSuccess(user.username, user.avatar);
        }
        function triggerSuccess(name, avatar) {
            document.getElementById('main-card-container').style.display = 'none';
            const overlay = document.getElementById('success-overlay');
            overlay.classList.remove('hidden');
            setTimeout(() => overlay.classList.remove('opacity-0'), 50);
            document.getElementById('welcome-user-text').innerText = `ยินดีต้อนรับ, @${name}!`;
            let timeLeft = 10;
            const timer = setInterval(() => {
                timeLeft--;
                document.getElementById('countdown-timer').innerText = timeLeft;
                if (timeLeft <= 0) clearInterval(timer);
            }, 1000);
            setTimeout(() => { window.location.href = 'main.html'; }, 10000);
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
            background-size: cover; background-position: center; background-repeat: no-repeat; background-attachment: fixed;
            transition: background-image 0.6s ease-in-out;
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
                        <div class="text-[10px] text-gray-400">เวลาเล่น</div>
                        <div id="profile-playtime" class="text-base font-bold text-purple-300">0 นาที</div>
                    </div>
                </div>
            </div>

            <nav class="glass-panel p-3 rounded-3xl neon-glow-card flex flex-col space-y-2">
                <button onclick="switchTab('home')" id="btn-tab-home" class="nav-btn w-full flex items-center space-x-3 px-4 py-3 rounded-2xl text-sm font-semibold transition bg-pink-600/30 border border-pink-500/60 text-pink-200">
                    <span>🏠</span><span>หน้าหลัก (Dashboard)</span>
                </button>
                <button onclick="switchTab('activities')" id="btn-tab-activities" class="nav-btn w-full flex items-center space-x-3 px-4 py-3 rounded-2xl text-sm font-semibold transition hover:bg-white/10 text-gray-300">
                    <span>🎯</span><span>กิจกรรมทั้งหมด</span>
                </button>
                <button onclick="switchTab('support')" id="btn-tab-support" class="nav-btn w-full flex items-center space-x-3 px-4 py-3 rounded-2xl text-sm font-semibold transition hover:bg-white/10 text-gray-300">
                    <span>💖</span><span>สนับสนุนเรา</span>
                </button>
                <button onclick="switchTab('stats')" id="btn-tab-stats" class="nav-btn w-full flex items-center space-x-3 px-4 py-3 rounded-2xl text-sm font-semibold transition hover:bg-white/10 text-gray-300">
                    <span>📊</span><span>สถิติแต้ม</span>
                </button>
                <button onclick="switchTab('redeem')" id="btn-tab-redeem" class="nav-btn w-full flex items-center space-x-3 px-4 py-3 rounded-2xl text-sm font-semibold transition hover:bg-white/10 text-gray-300">
                    <span>🎁</span><span>รับแลกรางวัล</span>
                </button>
                <button onclick="switchTab('settings')" id="btn-tab-settings" class="nav-btn w-full flex items-center space-x-3 px-4 py-3 rounded-2xl text-sm font-semibold transition hover:bg-white/10 text-gray-300">
                    <span>⚙️</span><span>ตั้งค่าโปรไฟล์</span>
                </button>
                <button onclick="logout()" class="w-full bg-red-500/20 text-red-300 py-2.5 rounded-2xl text-xs font-semibold transition">🚪 ออกจากระบบ</button>
            </nav>
        </aside>

        <!-- MAIN -->
        <main class="flex-grow">
            <!-- TAB 1 -->
            <div id="tab-home" class="tab-content block space-y-6">
                <div class="glass-panel p-6 md:p-8 rounded-3xl neon-glow-card">
                    <h1 class="text-2xl md:text-4xl font-extrabold neon-text mb-3">ยินดีต้อนรับสู่ ZENOPHONE × RX Script</h1>
                    <p class="text-gray-300 text-sm">เลือกทำภารกิจ เช็คอินรายวัน 120 ด่าน, ตอบคำถามสุดปั่น (200 ข้อ/วัน), ค้นหาของ, มินิเกมสุ่มของ และเมนูสนับสนุนเรา!</p>
                </div>
            </div>

            <!-- TAB 2: กิจกรรม (4 รายการ) -->
            <div id="tab-activities" class="tab-content hidden space-y-6">
                <div class="glass-panel p-6 rounded-3xl neon-glow-card">
                    <h2 class="text-2xl font-extrabold neon-text mb-6">กิจกรรมทั้งหมด</h2>
                    <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
                        <div onclick="openCheckinModal()" class="bg-black/40 border border-pink-500/30 p-5 rounded-2xl cursor-pointer hover:bg-pink-950/30 transition">
                            <div class="text-3xl mb-2">📅</div>
                            <h3 class="font-bold text-base text-pink-300">เช็คอินรายวัน (120 ด่าน)</h3>
                            <p class="text-xs text-gray-400">เช็คอินวันละ 1 ด่าน รีเซ็ตทุก 24 ชม.</p>
                        </div>
                        <div onclick="openTrollQuiz()" class="bg-black/40 border border-pink-500/30 p-5 rounded-2xl cursor-pointer hover:bg-pink-950/30 transition">
                            <div class="text-3xl mb-2">🤪</div>
                            <h3 class="font-bold text-base text-pink-300">ตอบคำถามสุดปั่น</h3>
                            <p class="text-xs text-gray-400">200 คำถามต่อวัน ถูก +5 PTS, ผิด -5 PTS</p>
                        </div>
                        <div onclick="openItemSearch()" class="bg-black/40 border border-pink-500/30 p-5 rounded-2xl cursor-pointer hover:bg-pink-950/30 transition">
                            <div class="text-3xl mb-2">🔍</div>
                            <h3 class="font-bold text-base text-pink-300">ค้นหาของ</h3>
                            <p class="text-xs text-gray-400">สุ่มกล่องสมบัติ (ลุ้นรับแต้ม หรือโดนลด 3 แต้ม!)</p>
                        </div>
                        <div onclick="openGachaModal()" class="bg-black/40 border border-pink-500/30 p-5 rounded-2xl cursor-pointer hover:bg-pink-950/30 transition">
                            <div class="text-3xl mb-2">📦</div>
                            <h3 class="font-bold text-base text-pink-300">มินิเกมสุ่มของ (สุ่มการ์ด)</h3>
                            <p class="text-xs text-gray-400">สุ่มการ์ดทอง, ปกติ, หรือการ์ดลดแต้ม!</p>
                        </div>
                    </div>
                </div>
            </div>

            <!-- TAB SUPPORT: เมนูสนับสนุน -->
            <div id="tab-support" class="tab-content hidden space-y-6">
                <div class="glass-panel p-6 md:p-8 rounded-3xl neon-glow-card text-center space-y-4">
                    <div class="w-16 h-16 bg-pink-500/20 border border-pink-500/50 rounded-full flex items-center justify-center text-3xl mx-auto neon-glow-btn">💖</div>
                    <h2 class="text-2xl font-extrabold neon-text">สนับสนุนผู้พัฒนา (Support Us)</h2>
                    <p class="text-xs text-gray-300 max-w-md mx-auto">หากชื่นชอบผลงานพอร์ทัลและสคริปต์ของเรา สามารถสนับสนุนเป็นกำลังใจได้ตามความสะดวกครับ</p>
                    <div class="bg-black/60 border border-pink-500/40 p-5 rounded-2xl max-w-sm mx-auto space-y-2">
                        <div class="text-xs text-gray-400">เบอร์ TrueMoney Wallet:</div>
                        <div class="text-2xl font-extrabold text-pink-300 tracking-wider">0624792643</div>
                        <div class="text-[11px] text-purple-300 pt-2 border-t border-pink-500/20">รับเฉพาะวอเล็ต ตามจำนวนที่ท่านจ่ายไหว ขอบคุณมากครับ! 🙏</div>
                    </div>
                </div>
            </div>

            <!-- TAB 3 -->
            <div id="tab-stats" class="tab-content hidden space-y-6">
                <div class="glass-panel p-6 rounded-3xl neon-glow-card">
                    <h2 class="text-2xl font-extrabold neon-text mb-4">สถิติคะแนน</h2>
                    <div id="stat-score" class="text-3xl font-extrabold text-pink-400">0 PTS</div>
                </div>
            </div>

            <!-- TAB 4: เมนูรับแลกรางวัล -->
            <div id="tab-redeem" class="tab-content hidden space-y-6">
                <div class="glass-panel p-6 md:p-8 rounded-3xl neon-glow-card">
                    <h2 class="text-2xl font-extrabold neon-text mb-2">🎁 โซนรับแลกรางวัล (แลกเวลาใช้งาน)</h2>
                    <p class="text-xs text-gray-300 mb-6">เลือกเวลาที่คุณต้องการแลกด้วยแต้มสะสมของคุณ:</p>
                    
                    <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 mb-6">
                        <div class="bg-black/40 border border-pink-500/30 p-4 rounded-2xl flex flex-col justify-between">
                            <div>
                                <div class="text-xl font-bold text-pink-300 mb-1">🕒 15 นาที</div>
                                <div class="text-sm font-semibold text-purple-300 mb-3">50 แต้ม</div>
                            </div>
                            <button onclick="redeemTime('15 นาที', 50)" class="w-full bg-pink-600 hover:bg-pink-500 text-white font-bold py-2 rounded-xl text-xs transition">รับแลก</button>
                        </div>
                        <div class="bg-black/40 border border-pink-500/30 p-4 rounded-2xl flex flex-col justify-between">
                            <div>
                                <div class="text-xl font-bold text-pink-300 mb-1">🕒 30 นาที</div>
                                <div class="text-sm font-semibold text-purple-300 mb-3">100 แต้ม</div>
                            </div>
                            <button onclick="redeemTime('30 นาที', 100)" class="w-full bg-pink-600 hover:bg-pink-500 text-white font-bold py-2 rounded-xl text-xs transition">รับแลก</button>
                        </div>
                        <div class="bg-black/40 border border-pink-500/30 p-4 rounded-2xl flex flex-col justify-between">
                            <div>
                                <div class="text-xl font-bold text-pink-300 mb-1">🕒 45 นาที</div>
                                <div class="text-sm font-semibold text-purple-300 mb-3">150 แต้ม</div>
                            </div>
                            <button onclick="redeemTime('45 นาที', 150)" class="w-full bg-pink-600 hover:bg-pink-500 text-white font-bold py-2 rounded-xl text-xs transition">รับแลก</button>
                        </div>
                        <div class="bg-black/40 border border-pink-500/30 p-4 rounded-2xl flex flex-col justify-between">
                            <div>
                                <div class="text-xl font-bold text-pink-300 mb-1">🕒 1 ชั่วโมง</div>
                                <div class="text-sm font-semibold text-purple-300 mb-3">200 แต้ม</div>
                            </div>
                            <button onclick="redeemTime('1 ชั่วโมง', 200)" class="w-full bg-pink-600 hover:bg-pink-500 text-white font-bold py-2 rounded-xl text-xs transition">รับแลก</button>
                        </div>
                        <div class="bg-black/40 border border-pink-500/30 p-4 rounded-2xl flex flex-col justify-between">
                            <div>
                                <div class="text-xl font-bold text-pink-300 mb-1">🕒 1 ชั่วโมง 30 นาที</div>
                                <div class="text-sm font-semibold text-purple-300 mb-3">300 แต้ม</div>
                            </div>
                            <button onclick="redeemTime('1 ชั่วโมง 30 นาที', 300)" class="w-full bg-pink-600 hover:bg-pink-500 text-white font-bold py-2 rounded-xl text-xs transition">รับแลก</button>
                        </div>
                        <div class="bg-black/40 border border-pink-500/30 p-4 rounded-2xl flex flex-col justify-between">
                            <div>
                                <div class="text-xl font-bold text-pink-300 mb-1">🕒 2 ชั่วโมง (สูงสุด)</div>
                                <div class="text-sm font-semibold text-purple-300 mb-3">400 แต้ม</div>
                            </div>
                            <button onclick="redeemTime('2 ชั่วโมง (สูงสุด)', 400)" class="w-full bg-pink-600 hover:bg-pink-500 text-white font-bold py-2 rounded-xl text-xs transition">รับแลก</button>
                        </div>
                    </div>

                    <!-- ส่วนแสดงลิงก์และข้อความเฉพาะตอนกดรับแลก -->
                    <div id="redeem-link-container" class="hidden bg-black/60 border border-pink-500/50 p-4 rounded-2xl space-y-3">
                        <h3 class="font-bold text-sm text-pink-300">✨ ลิงก์และข้อมูลการแลกรับของคุณ:</h3>
                        <div>
                            <label class="block text-[11px] text-gray-400 mb-1">ลิงก์สำหรับส่งข้อมูล:</label>
                            <input id="redeem-url-output" type="text" readonly class="w-full bg-black/80 border border-pink-500/30 rounded-xl p-2.5 text-xs text-pink-300 focus:outline-none mb-2">
                            <button onclick="copyRedeemLink()" class="w-full bg-pink-600 hover:bg-pink-500 text-white font-bold py-2 rounded-xl text-xs transition mb-3">🔗 คัดลอกลิงก์</button>
                        </div>
                        <div>
                            <label class="block text-[11px] text-gray-400 mb-1">ข้อความรายละเอียด:</label>
                            <textarea id="redeem-text-output" readonly rows="3" class="w-full bg-black/80 border border-pink-500/30 rounded-xl p-2.5 text-xs text-pink-200 focus:outline-none mb-2"></textarea>
                            <button onclick="copyRedeemText()" class="w-full bg-purple-600 hover:bg-purple-500 text-white font-bold py-2 rounded-xl text-xs transition">📋 คัดลอกข้อความทั้งหมด</button>
                        </div>
                    </div>
                </div>
            </div>

            <!-- TAB 5 -->
            <div id="tab-settings" class="tab-content hidden space-y-6">
                <div class="glass-panel p-6 rounded-3xl neon-glow-card space-y-4">
                    <h2 class="text-2xl font-extrabold neon-text mb-4">ตั้งค่าโปรไฟล์</h2>
                    <input id="setting-username" type="text" class="w-full bg-black/60 border border-pink-500/40 rounded-xl px-4 py-2.5 text-sm text-white">
                    <input id="setting-avatar" type="text" class="w-full bg-black/60 border border-pink-500/40 rounded-xl px-4 py-2.5 text-sm text-white">
                    <button onclick="saveProfileSettings()" class="bg-pink-600 text-white font-bold px-6 py-3 rounded-xl text-xs">บันทึก</button>
                </div>
            </div>
        </main>
    </div>

    <!-- MODAL: เช็คอิน -->
    <div id="checkin-modal" class="fixed inset-0 z-50 bg-black/80 flex items-center justify-center p-4 hidden">
        <div class="glass-panel p-6 rounded-3xl w-full max-w-md text-center">
            <h3 class="font-extrabold text-pink-300 text-base mb-2">📅 เช็คอินรายวัน (120 ด่าน)</h3>
            <div class="text-2xl font-bold text-pink-400 mb-2" id="current-checkin-level">ด่านที่ 1 / 120</div>
            <div id="checkin-status-msg" class="text-xs text-yellow-300 mb-4"></div>
            <button id="btn-do-checkin" onclick="doCheckin()" class="w-full bg-pink-600 text-white font-bold py-3 rounded-xl text-xs">เช็คอินรับแต้ม (+20 PTS)</button>
            <button onclick="document.getElementById('checkin-modal').classList.add('hidden')" class="mt-3 text-xs text-gray-400">ปิด</button>
        </div>
    </div>

    <!-- MODAL: ตอบคำถามสุดปั่น (200 คำถามต่อวัน) -->
    <div id="troll-modal" class="fixed inset-0 z-50 bg-black/80 flex items-center justify-center p-4 hidden">
        <div class="glass-panel p-6 rounded-3xl w-full max-w-lg text-center">
            <div class="flex justify-between items-center mb-3 pb-2 border-b border-pink-500/35">
                <h3 class="font-extrabold text-pink-300 text-base">🤪 ตอบคำถามสุดปั่น</h3>
                <span id="quiz-counter" class="text-xs text-purple-300 font-semibold">ข้อที่ 1 / 200</span>
            </div>
            <div id="quiz-question" class="text-sm font-semibold bg-black/40 p-4 rounded-2xl mb-3 text-left"></div>
            <div id="quiz-options" class="grid grid-cols-1 gap-2 mb-3"></div>
            <div id="quiz-result" class="mt-2 text-center text-sm font-bold hidden"></div>
            <button onclick="document.getElementById('troll-modal').classList.add('hidden')" class="mt-2 text-xs text-gray-400 w-full text-center">ปิดหน้าต่าง</button>
        </div>
    </div>

    <!-- MODAL: ค้นหาของ -->
    <div id="search-modal" class="fixed inset-0 z-50 bg-black/80 flex items-center justify-center p-4 hidden">
        <div class="glass-panel p-6 rounded-3xl w-full max-w-md text-center">
            <h3 class="font-extrabold text-pink-300 text-base mb-3">🔍 ค้นหาของ (ลุ้นรับแต้ม หรือโดนลดแต้ม!)</h3>
            <div class="grid grid-cols-3 gap-3 mb-4">
                <button onclick="pickSearchBox()" class="bg-black/60 p-6 rounded-2xl text-3xl hover:bg-pink-950 transition">📦</button>
                <button onclick="pickSearchBox()" class="bg-black/60 p-6 rounded-2xl text-3xl hover:bg-pink-950 transition">📦</button>
                <button onclick="pickSearchBox()" class="bg-black/60 p-6 rounded-2xl text-3xl hover:bg-pink-950 transition">📦</button>
            </div>
            <div id="search-result" class="text-sm font-bold min-h-[2rem]"></div>
            <button onclick="document.getElementById('search-modal').classList.add('hidden')" class="mt-3 text-xs text-gray-400">ปิด</button>
        </div>
    </div>

    <!-- MODAL: สุ่มของ (GACHA) พร้อม GIF เต็มจอ -->
    <div id="gacha-modal" class="fixed inset-0 z-50 bg-black flex flex-col items-center justify-center p-4 hidden">
        <div id="gacha-menu" class="text-center space-y-4">
            <h3 class="text-2xl font-extrabold neon-text">📦 มินิเกมสุ่มการ์ดพิเศษ</h3>
            <p class="text-xs text-gray-300">ทอง 10% (+10 PTS) | ปกติ 45% (+2 PTS) | ลดแต้ม 20% (-5 PTS) | เกลือ 25% (0 PTS)</p>
            <div class="flex gap-4 justify-center">
                <button onclick="doGacha(1)" class="bg-pink-600 text-white font-bold py-3 px-6 rounded-xl text-xs">สุ่ม 1 รอบ (10 แต้ม)</button>
                <button onclick="doGacha(10)" class="bg-purple-600 text-white font-bold py-3 px-6 rounded-xl text-xs">สุ่ม 10 รอบ (40 แต้ม)</button>
            </div>
            <button onclick="closeGachaModal()" class="block mx-auto mt-4 text-xs text-gray-400">ปิดหน้าต่าง</button>
        </div>

        <div id="gacha-animation" class="hidden inset-0 absolute bg-black flex flex-col items-center justify-center z-50">
            <img src="https://media1.giphy.com/media/vt4UyTpxPLtytijrIQ/giphy.gif" class="w-full max-w-lg h-auto object-contain" alt="Gacha Anim">
            <p class="text-sm text-pink-300 mt-4 animate-pulse">กำลังสุ่มเปิดการ์ด...</p>
        </div>

        <div id="gacha-result-view" class="hidden text-center space-y-4 max-w-md w-full">
            <div id="gacha-gif-gold-container" class="hidden">
                <img src="https://media3.giphy.com/media/O4dW6bffssa1somUWY/giphy.gif" class="w-full h-48 object-contain mb-2" alt="Gold Anim">
            </div>
            <div id="gacha-result-text" class="text-base font-bold text-pink-300 bg-black/80 p-5 rounded-2xl border border-pink-500/50"></div>
            <button onclick="resetGachaView()" class="bg-white/20 text-white text-xs font-semibold py-2.5 px-6 rounded-xl">สุ่มอีกครั้ง</button>
            <button onclick="closeGachaModal()" class="block mx-auto text-xs text-gray-400 mt-2">กลับสู่เมนูหลัก</button>
        </div>
    </div>

    <script>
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
            if (currentUser.score === undefined) currentUser.score = 0;
            if (currentUser.sessionStart === undefined) currentUser.sessionStart = Date.now();
            if (currentUser.totalPlaytimeSec === undefined) currentUser.totalPlaytimeSec = 0;
            if (currentUser.checkinDay === undefined) currentUser.checkinDay = 1;
            if (currentUser.lastCheckinTime === undefined) currentUser.lastCheckinTime = 0;
            if (!currentUser.createdAt) currentUser.createdAt = new Date().toLocaleString('th-TH');
            if (!currentUser.avatar) currentUser.avatar = 'https://s1.zerochan.net/Chou.Kaguya-hime.600.4652963.jpg';
            if (!currentUser.answeredQuestions) currentUser.answeredQuestions = [];
            if (!currentUser.lastQuizDate) currentUser.lastQuizDate = "";

            updateProfileUI();
            updateBackground(0);
        };

        function updateProfileUI() {
            document.getElementById('profile-username').innerText = `@${currentUser.username}`;
            if (currentUser.avatar) document.getElementById('profile-avatar').innerHTML = `<img src="${currentUser.avatar}" class="w-full h-full object-cover">`;
            document.getElementById('profile-score').innerText = `${currentUser.score} PTS`;
            if (document.getElementById('stat-score')) document.getElementById('stat-score').innerText = `${currentUser.score} PTS`;
            if (document.getElementById('setting-username')) document.getElementById('setting-username').value = currentUser.username;
            if (document.getElementById('setting-avatar')) document.getElementById('setting-avatar').value = currentUser.avatar || '';
        }

        function saveUserSession() {
            localStorage.setItem('current_logged_user', JSON.stringify(currentUser));
            let users = JSON.parse(localStorage.getItem('portal_users')) || [];
            const idx = users.findIndex(u => u.email === currentUser.email);
            if (idx !== -1) { users[idx] = currentUser; localStorage.setItem('portal_users', JSON.stringify(users)); }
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

        // เมนูรับแลกรางวัล (สร้างลิงก์พร้อมข้อความรายละเอียด)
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

        // สร้างฐานข้อมูลคำถามสุดปั่น 200 ข้อ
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
                currentUser.score = Math.max(0, currentUser.score - 3);
                res.className = "text-sm font-bold text-red-400";
                res.innerText = `⚠️ 🪤 อ๊าก! เจอเข้ากับกับดัก โดนลด -3 แต้ม!`;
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
            document.getElementById('gacha-result-view').classList.add('hidden');
        }
        function doGacha(rounds) {
            const cost = rounds === 1 ? 10 : 40;
            if (currentUser.score < cost) { alert(`⚠️ แต้มไม่พอ ต้องการ ${cost} PTS`); return; }
            currentUser.score -= cost;
            saveUserSession(); updateProfileUI();

            document.getElementById('gacha-menu').classList.add('hidden');
            document.getElementById('gacha-animation').classList.remove('hidden');

            setTimeout(() => {
                document.getElementById('gacha-animation').classList.add('hidden');
                document.getElementById('gacha-result-view').classList.remove('hidden');

                let totalEarned = 0, goldCount = 0, normalCount = 0, penaltyCount = 0;
                for (let i = 0; i < rounds; i++) {
                    const r = Math.random() * 100;
                    if (r < 10) { 
                        totalEarned += 10; 
                        goldCount++; 
                    } else if (r < 55) { 
                        totalEarned += 2; 
                        normalCount++; 
                    } else if (r < 75) { 
                        totalEarned -= 5; 
                        penaltyCount++; 
                    }
                }
                
                currentUser.score = Math.max(0, currentUser.score + totalEarned);
                saveUserSession(); updateProfileUI();

                const textDiv = document.getElementById('gacha-result-text');
                const goldContainer = document.getElementById('gacha-gif-gold-container');
                if (goldCount > 0) {
                    goldContainer.classList.remove('hidden');
                } else {
                    goldContainer.classList.add('hidden');
                }

                textDiv.innerHTML = `🌟 ผลการสุ่ม (${rounds} รอบ):<br>
                    - การ์ดทอง: ${goldCount} ใบ<br>
                    - การ์ดปกติ: ${normalCount} ใบ<br>
                    - การ์ดลดแต้ม: ${penaltyCount} ใบ (-5 PTS/ใบ)<br>
                    แต้มสุทธิที่ได้รับ: <span class="${totalEarned >= 0 ? 'text-pink-400' : 'text-red-400'} font-extrabold">${totalEarned >= 0 ? '+' + totalEarned : totalEarned} PTS</span>`;
            }, 3500);
        }

        function saveProfileSettings() {
            const name = document.getElementById('setting-username').value.trim();
            const avatar = document.getElementById('setting-avatar').value.trim();
            if (!name) return;
            currentUser.username = name;
            if (avatar) currentUser.avatar = avatar;
            saveUserSession(); updateProfileUI();
            alert('✨ บันทึกสำเร็จ!');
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

class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=Directory, **kwargs)

with socketserver.TCPServer(("", PORT), Handler) as httpd:
    print(f"🚀 Server running on http://localhost:{PORT}")
    httpd.serve_forever()
