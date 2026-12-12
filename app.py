from datetime import datetime
import hashlib
import json
import time
import streamlit as st

APP_VERSION = "1.2.0"
LATEST_VERSION = "1.3.0"

PREFERRED_ORDER = (
    "sha256",
    "sha512",
    "sha3_256",
    "sha3_512",
    "blake2b",
    "blake2s",
    "sha224",
    "sha384",
    "sha3_224",
    "sha3_384",
    "sha1",
    "md5",
    "ripemd160",
    "sm3",
)


def get_available_algorithms() -> list[str]:
    """Muhitda mavjud bo'lgan barcha standart digest algoritmlarni qaytaradi."""
    available = set(getattr(hashlib, "algorithms_available", ()))
    excluded_prefixes = ("shake_",)

    ordered = [
        name
        for name in PREFERRED_ORDER
        if name in available and not name.startswith(excluded_prefixes)
    ]
    others = sorted(
        name
        for name in available
        if name not in ordered and not name.startswith(excluded_prefixes)
    )
    return ordered + others


ALGORITHMS: tuple[str, ...] = tuple(get_available_algorithms()) or (
    "md5",
    "sha1",
    "sha256",
    "sha512",
)

st.set_page_config(
    page_title="HashGuard Suite",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

for k, v in {
    "theme": "dark",
    "lang": "UZ",
    "nav": "hash",
    "history": [],
    "update_checked": False,
    "current_version": APP_VERSION,
    "ai_messages": [],
}.items():
    if k not in st.session_state:
        st.session_state[k] = v

UI_TEXT = {
    "UZ": {
        "app_name": "HashGuard",
        "subtitle": "Ma’lumotlar xeshi, yaxlitlik tekshiruvi, hujum simulyatsiyasi va AI tahlil",
        "back": "⬅️ Orqaga",
        "dark": "🌙 Qora",
        "light": "☀️ Oq",
        "menu_hash": "🔐 Xesh Hisoblash",
        "menu_verify": "✅ Yaxlitlik Tekshiruvi",
        "menu_attack": "⚔️ Hujum Simulyatsiyasi",
        "menu_avalanche": "🌊 Avalanche Effekti",
        "menu_ai": "🤖 AI Yordamchi",
        "menu_about": "ℹ️ Dastur Haqida",
        "version": "Versiya",
        "check_update": "🔄 Yangilanishni tekshirish",
        "update_now": "⬆️ Yangi versiyaga o‘tish",
        "up_to_date": "Siz eng so‘nggi versiyadan foydalanyapsiz.",
        "update_avail": "Yangi versiya mavjud!",
        "updated_msg": "Dastur yangilandi!",
        "ai_placeholder": "Masalan: Dictionary hujumi, Salt, MD5 yoki SHA-256 haqida so‘rang...",
        "chunk_label": "Chunk o‘lchami",
        "chunk_desc": "faylni bloklab o‘qish",
    },
    "RU": {
        "app_name": "HashGuard",
        "subtitle": "Хеширование, проверка целостности, симуляция атак и AI-помощник",
        "back": "⬅️ Назад",
        "dark": "🌙 Тёмная",
        "light": "☀️ Светлая",
        "menu_hash": "🔐 Хеширование",
        "menu_verify": "✅ Проверка Целостности",
        "menu_attack": "⚔️ Симуляция Атак",
        "menu_avalanche": "🌊 Лавинный Эффект",
        "menu_ai": "🤖 AI Помощник",
        "menu_about": "ℹ️ О Программе",
        "version": "Версия",
        "check_update": "🔄 Проверить обновления",
        "update_now": "⬆️ Обновить до новой версии",
        "up_to_date": "У вас установлена актуальная версия.",
        "update_avail": "Доступна новая версия!",
        "updated_msg": "Программа обновлена!",
        "ai_placeholder": "Спросите об атаке по словарю, соли (salt), MD5 или SHA-256...",
        "chunk_label": "Размер chunk",
        "chunk_desc": "поблочное чтение файла",
    },
    "EN": {
        "app_name": "HashGuard",
        "subtitle": "Data hashing, integrity checks, attack simulation & AI assistant",
        "back": "⬅️ Back",
        "dark": "🌙 Dark",
        "light": "☀️ Light",
        "menu_hash": "🔐 Hash Calculator",
        "menu_verify": "✅ Integrity Check",
        "menu_attack": "⚔️ Attack Simulation",
        "menu_avalanche": "🌊 Avalanche Effect",
        "menu_ai": "🤖 AI Assistant",
        "menu_about": "ℹ️ About App",
        "version": "Version",
        "check_update": "🔄 Check for updates",
        "update_now": "⬆️ Update to latest version",
        "up_to_date": "You are on the latest version.",
        "update_avail": "A new version is available!",
        "updated_msg": "Application updated!",
        "ai_placeholder": "Ask about dictionary attacks, salting, MD5, or SHA-256...",
        "chunk_label": "Chunk size",
        "chunk_desc": "chunked file reading",
    },
}

t = UI_TEXT[st.session_state.lang]


def navigate_to(target: str):
    if st.session_state.nav != target:
        st.session_state.history.append(st.session_state.nav)
        st.session_state.nav = target


def go_back():
    if st.session_state.history:
        st.session_state.nav = st.session_state.history.pop()


if st.session_state.theme == "dark":
    bg_main, bg_card, bg_tile = "#0b1120", "#111827", "#0f172a"
    text_main, text_muted = "#f8fafc", "#94a3b8"
    border_col, accent = "rgba(148, 163, 184, 0.2)", "#14b8a6"
else:
    bg_main, bg_card, bg_tile = "#f1f5f9", "#ffffff", "#f8fafc"
    text_main, text_muted = "#0f172a", "#475569"
    border_col, accent = "rgba(15, 23, 42, 0.14)", "#0d9488"

st.markdown(
    f"""
    <style>
        .stApp {{
            background-color: {bg_main};
            color: {text_main};
        }}
        [data-testid="stSidebar"] .block-container {{
            padding-top: 0.75rem !important;
            padding-bottom: 0.75rem !important;
        }}
        [data-testid="stSidebar"] .stButton > button {{
            padding-top: 0.28rem !important;
            padding-bottom: 0.28rem !important;
            min-height: 2rem !important;
            font-size: 0.84rem !important;
        }}
        [data-testid="stSidebar"] hr {{
            margin-top: 0.45rem !important;
            margin-bottom: 0.45rem !important;
        }}
        .hero-box {{
            background: linear-gradient(135deg, #0f172a 0%, #1e293b 55%, {accent} 100%);
            padding: 1.05rem 1.3rem;
            border-radius: 16px;
            color: #ffffff;
            margin-bottom: 0.9rem;
            border: 1px solid rgba(255,255,255,0.12);
        }}
        .hero-box h2 {{
            margin: 0;
            font-size: 1.4rem;
            font-weight: 800;
        }}
        .hero-box p {{
            margin: 0.2rem 0 0 0;
            font-size: 0.88rem;
            color: #e2e8f0;
        }}
        .ui-card {{
            background-color: {bg_card};
            border: 1px solid {border_col};
            border-radius: 14px;
            padding: 0.95rem 1.05rem;
            margin-bottom: 0.8rem;
        }}
        .hash-box {{
            background-color: {bg_tile};
            border: 1px solid {border_col};
            border-left: 4px solid {accent};
            border-radius: 12px;
            padding: 0.7rem 0.9rem;
            margin-bottom: 0.55rem;
        }}
        .hash-meta {{
            font-size: 0.75rem;
            font-weight: 700;
            color: {accent};
            margin-bottom: 0.2rem;
        }}
        .hash-code {{
            font-family: "Consolas", monospace;
            font-size: 0.84rem;
            color: {text_main};
            word-break: break-all;
            user-select: all;
        }}
        .muted-note {{
            color: {text_muted};
            font-size: 0.85rem;
        }}
    </style>
    """,
    unsafe_allow_html=True,
)


def hash_text(text: str, algo: str) -> str:
    h = hashlib.new(algo)
    h.update(text.encode("utf-8"))
    return h.hexdigest()


def hash_file(uploaded_file, algo: str, chunk_size: int = 8192) -> str:
    h = hashlib.new(algo)
    uploaded_file.seek(0)
    while True:
        chunk = uploaded_file.read(chunk_size)
        if not chunk:
            break
        h.update(chunk)
    return h.hexdigest()


def bit_diff_stats(hex_a: str, hex_b: str) -> tuple[int, int, float]:
    total_bits = len(hex_a) * 4
    diff_bits = (int(hex_a, 16) ^ int(hex_b, 16)).bit_count()
    pct = (diff_bits / total_bits) * 100 if total_bits else 0.0
    return diff_bits, total_bits, pct


def ai_reply(prompt: str, lang: str) -> str:
    q = prompt.lower()
    if any(k in q for k in ["dictionary", "lug‘at", "brute", "словарь", "перебор"]):
        return (
            "Lug‘at / Brute-force hujumida tajovuzkor keng tarqalgan parollar yoki kalitlar ro‘yxatini xeshlab, maqsad xesh bilan solishtiradi. "
            "Bunga qarshi murakkab parol, kalit cho‘zish (PBKDF2/Argon2) va har bir qiymat uchun unikal **Salt** qo‘llaniladi."
        )
    if any(k in q for k in ["salt", "соль", "tuz"]):
        return (
            "**Salt** — xeshlashdan oldin ma’lumotga qo‘shiladigan tasodifiy qiymat. U bir xil parol/matnlarning xeshini turlicha qiladi va oldindan hisoblangan jadval (Rainbow Table) hujumlarini bartaraf etadi."
        )
    if any(k in q for k in ["md5", "sha-1", "sha1", "xavfsiz", "ненадёжн", "broken"]):
        return (
            "MD5 va SHA-1 da amaliy kolliziya hujumlari topilgani sababli ularga muhim yaxlitlik/imzo vazifalarini ishonib bo‘lmaydi. "
            "Zamonaviy tekshiruvlar uchun SHA-256 yoki SHA-512 tavsiya etiladi."
        )
    if any(k in q for k in ["avalanche", "ko‘chki", "лавин", "1 belgi", "1 символ"]):
        return (
            "Avalanche effekti kirishdagi 1 ta belgi yoki bit o‘zgarganda xesh bitlarining qariyb 50% atrofida keskin o‘zgarishini anglatadi."
        )
    return "HashGuard AI yordamchisi: Dictionary/Brute-force hujumlari, Salt roli, MD5/SHA-1 zaifliklari, Avalanche effekti va fayl yaxlitligi bo‘yicha savol bering."


default_selected = [a for a in ("md5", "sha256", "sha512") if a in ALGORITHMS] or list(
    ALGORITHMS[:3]
)

# IXCHAM SIDEBAR
with st.sidebar:
    st.markdown(f"**🛡️ {t['app_name']}** `v{st.session_state.current_version}`")

    s_col1, s_col2 = st.columns([1, 1.35])
    with s_col1:
        lang_val = st.selectbox(
            "Til",
            options=["UZ", "RU", "EN"],
            index=["UZ", "RU", "EN"].index(st.session_state.lang),
            label_visibility="collapsed",
        )
        if lang_val != st.session_state.lang:
            st.session_state.lang = lang_val
            st.rerun()
    with s_col2:
        theme_val = st.radio(
            "Rejim",
            options=["dark", "light"],
            format_func=lambda x: t["dark"] if x == "dark" else t["light"],
            index=0 if st.session_state.theme == "dark" else 1,
            horizontal=True,
            label_visibility="collapsed",
        )
        if theme_val != st.session_state.theme:
            st.session_state.theme = theme_val
            st.rerun()

    st.divider()

    for key, label in [
        ("hash", t["menu_hash"]),
        ("verify", t["menu_verify"]),
        ("attack", t["menu_attack"]),
        ("avalanche", t["menu_avalanche"]),
        ("ai", t["menu_ai"]),
        ("about", t["menu_about"]),
    ]:
        if st.button(
            label,
            key=f"nav_{key}",
            use_container_width=True,
            type="primary" if st.session_state.nav == key else "secondary",
        ):
            navigate_to(key)
            st.rerun()

    st.divider()

    selected_algos = st.multiselect(
        "Algoritmlar",
        options=list(ALGORITHMS),
        default=default_selected,
        label_visibility="collapsed",
    )
    chunk_kb = st.select_slider(
        "Chunk KB",
        options=[4, 8, 16, 32, 64],
        value=8,
        label_visibility="collapsed",
    )
    st.markdown(
        f'<div class="muted-note">📦 <b>{t["chunk_label"]}:</b> {chunk_kb} KB ({chunk_kb * 1024:,} bayt) — {t["chunk_desc"]}</div>',
        unsafe_allow_html=True,
    )

if not selected_algos:
    selected_algos = [ALGORITHMS[0]]

# Yuqori panel + Back tugmasi
b_col, h_col = st.columns([1, 6])
with b_col:
    if st.button(
        t["back"],
        disabled=len(st.session_state.history) == 0,
        use_container_width=True,
    ):
        go_back()
        st.rerun()
with h_col:
    st.markdown(
        f"""
        <div class="hero-box">
            <h2>🛡️ {t["app_name"]} <span style="font-size:0.82rem; opacity:0.85;">v{st.session_state.current_version}</span></h2>
            <p>{t["subtitle"]}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

page = st.session_state.nav

# 1. XESH HISOBLASH
if page == "hash":
    st.markdown('<div class="ui-card">', unsafe_allow_html=True)
    mode = st.radio(
        "Manba:", ["Matn", "Fayl"], horizontal=True, label_visibility="collapsed"
    )
    computed_hashes: dict[str, str] = {}
    source_label = ""

    if mode == "Matn":
        txt = st.text_area(
            "Matn:",
            height=115,
            placeholder="Masalan: Kiberxavfsizlik — ma'lumotlar yaxlitligi",
        )
        if txt:
            source_label = f"Matn ({len(txt.encode('utf-8'))} B)"
            for algo in selected_algos:
                computed_hashes[algo] = hash_text(txt, algo)
    else:
        up = st.file_uploader("Fayl:")
        if up:
            source_label = f"{up.name} ({up.size:,} B)"
            for algo in selected_algos:
                computed_hashes[algo] = hash_file(up, algo, chunk_size=chunk_kb * 1024)
    st.markdown("</div>", unsafe_allow_html=True)

    if computed_hashes:
        for algo, digest in computed_hashes.items():
            st.markdown(
                f'<div class="hash-box"><div class="hash-meta">{algo.upper()} ({len(digest)*4} bit)</div><div class="hash-code">{digest}</div></div>',
                unsafe_allow_html=True,
            )
        payload = {
            "version": st.session_state.current_version,
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "source": source_label,
            "hashes": {k.upper(): v for k, v in computed_hashes.items()},
        }
        c1, c2 = st.columns(2)
        with c1:
            st.download_button(
                "📄 .TXT",
                "\n".join([f"{k.upper()}: {v}" for k, v in computed_hashes.items()]),
                "hash_report.txt",
                use_container_width=True,
            )
        with c2:
            st.download_button(
                "🧾 .JSON",
                json.dumps(payload, indent=2, ensure_ascii=False),
                "hash_report.json",
                use_container_width=True,
            )

# 2. YAXLITLIK TEKSHIRUVI
elif page == "verify":
    st.markdown('<div class="ui-card">', unsafe_allow_html=True)
    default_v_idx = ALGORITHMS.index("sha256") if "sha256" in ALGORITHMS else 0
    v_algo = st.selectbox("Algoritm:", options=list(ALGORITHMS), index=default_v_idx)
    expected = st.text_input("Etalon xesh qiymat:").strip().lower()
    v_mode = st.radio("Manba:", ["Matn", "Fayl"], horizontal=True, key="v_src")
    actual = None
    if v_mode == "Matn":
        v_txt = st.text_area("Tekshiriladigan matn:", height=90)
        if v_txt:
            actual = hash_text(v_txt, v_algo)
    else:
        v_f = st.file_uploader("Tekshiriladigan fayl:", key="v_f")
        if v_f:
            actual = hash_file(v_f, v_algo, chunk_size=chunk_kb * 1024)
    st.markdown("</div>", unsafe_allow_html=True)

    if expected and actual:
        if actual == expected:
            st.success("✅ MOS KELDI — Ma'lumot yaxlitligi saqlangan.")
        else:
            st.error(
                "❌ MOS KELMADI — Ma'lumot o‘zgargan yoki xesh boshqa."
            )

# 3. HUJUM SIMULYATSIYASI
elif page == "attack":
    st.markdown('<div class="ui-card">', unsafe_allow_html=True)
    sim_type = st.radio(
        "Simulyatsiya ssenariysi:",
        [
            "Dictionary / Parol xeshini topish (Salt ta’siri bilan)",
            "Fayl yaxlitligini buzish (Tampering / MITM)",
        ],
        horizontal=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)

    if sim_type.startswith("Dictionary"):
        st.markdown('<div class="ui-card">', unsafe_allow_html=True)
        atk_algo = st.selectbox(
            "Xesh algoritmi:",
            options=list(ALGORITHMS),
            index=ALGORITHMS.index("md5") if "md5" in ALGORITHMS else 0,
        )
        secret_candidate = st.text_input(
            "Maqsad sirli qiymat / parol:", value="admin123"
        )
        salt_val = st.text_input(
            "Salt (ixtiyoriy himoya tuzi):",
            value="",
            placeholder="Masalan: x9#k2",
        )
        wordlist_raw = st.text_area(
            "Lug‘at (har qatorda bitta nomzod):",
            value="123456\npassword\nadmin\nadmin123\nqwerty\ntatu2026",
            height=110,
        )
        run_sim = st.button(
            "⚔️ Hujum simulyatsiyasini ishga tushirish",
            type="primary",
            use_container_width=True,
        )
        st.markdown("</div>", unsafe_allow_html=True)

        if run_sim:
            t0 = time.perf_counter()
            target_hash = hash_text(secret_candidate + salt_val, atk_algo)
            candidates = [
                line.strip() for line in wordlist_raw.splitlines() if line.strip()
            ]
            found = None
            attempts = 0

            for word in candidates:
                attempts += 1
                if hash_text(word + salt_val, atk_algo) == target_hash:
                    found = word
                    break

            elapsed_ms = (time.perf_counter() - t0) * 1000
            st.caption(f"Maqsad xesh ({atk_algo.upper()}): `{target_hash}`")

            if found is not None and not salt_val:
                st.error(
                    f"🔓 TOPILDI: Lug‘atdagi **«{found}»** mos keldi ({attempts} urinish, {elapsed_ms:.2f} ms). Salt yo‘qligi sabab lug‘at hujumi muvaffaqiyatli bo‘ldi."
                )
            elif found is not None and salt_val:
                st.warning(
                    f"⚠️ Lug‘atda **«{found}»** topildi, lekin real hujumda **Salt** maxfiy/unikal bo‘lsa, oldindan hisoblangan xeshlar mos kelmaydi."
                )
            else:
                st.success(
                    f"🛡️ HIMOYALANGAN: {attempts} ta urinishda lug‘atdan mos qiymat topilmadi ({elapsed_ms:.2f} ms)."
                )
    else:
        st.markdown('<div class="ui-card">', unsafe_allow_html=True)
        f_algo = st.selectbox(
            "Nazorat algoritmi:",
            options=list(ALGORITHMS),
            index=ALGORITHMS.index("sha256") if "sha256" in ALGORITHMS else 0,
            key="tamper_algo",
        )
        orig_content = st.text_area(
            "Asl hujjat / konfiguratsiya mazmuni:",
            value="ALLOW_ADMIN=false\nLIMIT=100",
            height=85,
        )
        tampered_content = st.text_area(
            "Hujumchi o‘zgartirgan nusxa:",
            value="ALLOW_ADMIN=true\nLIMIT=100",
            height=85,
        )
        st.markdown("</div>", unsafe_allow_html=True)

        h_orig = hash_text(orig_content, f_algo)
        h_temp = hash_text(tampered_content, f_algo)
        st.markdown(
            f'<div class="hash-box"><div class="hash-meta">ASL XESH ({f_algo.upper()})</div><div class="hash-code">{h_orig}</div></div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            f'<div class="hash-box"><div class="hash-meta">O‘ZGARGAN NUSXA XESHI ({f_algo.upper()})</div><div class="hash-code">{h_temp}</div></div>',
            unsafe_allow_html=True,
        )

        if h_orig == h_temp:
            st.success("✅ O‘zgarish aniqlanmadi (mazmun bir xil).")
        else:
            st.error(
                "🚨 HUJUM / O‘ZGARTIRISH ANIQLANDI: Xesh qiymatlari mos kelmadi, ma’lumot yaxlitligi buzilgan!"
            )

# 4. AVALANCHE EFFEKTI
elif page == "avalanche":
    st.markdown('<div class="ui-card">', unsafe_allow_html=True)
    av_algo = st.selectbox(
        "Algoritm:",
        options=list(ALGORITHMS),
        index=ALGORITHMS.index("sha256") if "sha256" in ALGORITHMS else 0,
        key="av_a",
    )
    s1 = st.text_input("1-matn:", value="Salom dunyo")
    default_s2 = (
        (s1[:-1] + ("a" if not s1.endswith("a") else "b")) if s1 else "Salom dunya"
    )
    s2 = st.text_input("1 belgi o‘zgargan matn:", value=default_s2)
    st.markdown("</div>", unsafe_allow_html=True)

    if s1 and s2:
        h1, h2 = hash_text(s1, av_algo), hash_text(s2, av_algo)
        diff_b, tot_b, pct = bit_diff_stats(h1, h2)
        m1, m2 = st.columns(2)
        m1.metric("Bit o‘zgarishi", f"{pct:.1f}%", f"{diff_b}/{tot_b} bit")
        m2.metric("Algoritm", av_algo.upper())
        st.markdown(
            f'<div class="hash-box"><div class="hash-meta">1-XESH</div><div class="hash-code">{h1}</div></div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            f'<div class="hash-box"><div class="hash-meta">2-XESH</div><div class="hash-code">{h2}</div></div>',
            unsafe_allow_html=True,
        )

# 5. AI YORDAMCHI
elif page == "ai":
    st.markdown('<div class="ui-card">', unsafe_allow_html=True)
    for msg in st.session_state.ai_messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])
    q = st.chat_input(t["ai_placeholder"])
    if q:
        st.session_state.ai_messages.append({"role": "user", "content": q})
        st.session_state.ai_messages.append(
            {"role": "assistant", "content": ai_reply(q, st.session_state.lang)}
        )
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

# 6. DASTUR HAQIDA
elif page == "about":
    st.markdown('<div class="ui-card">', unsafe_allow_html=True)
    st.markdown(
        f"### {t['app_name']} — {t['version']} `{st.session_state.current_version}`"
    )
    st.markdown(
        '<p class="muted-note">Python + Streamlit asosida ishlab chiqilgan kriptografik xesh va yaxlitlik tizimi.</p>',
        unsafe_allow_html=True,
    )

    if st.button(t["check_update"], use_container_width=True):
        st.session_state.update_checked = True

    if st.session_state.update_checked:
        if st.session_state.current_version < LATEST_VERSION:
            st.warning(
                f"{t['update_avail']} (`v{st.session_state.current_version}` → `v{LATEST_VERSION}`)"
            )
            if st.button(t["update_now"], type="primary", use_container_width=True):
                st.session_state.current_version = LATEST_VERSION
                st.session_state.update_checked = False
                st.success(f"{t['updated_msg']} (`v{LATEST_VERSION}`)")
                st.rerun()
        else:
            st.success(f"{t['up_to_date']} (`v{st.session_state.current_version}`)")
    st.markdown("</div>", unsafe_allow_html=True)
