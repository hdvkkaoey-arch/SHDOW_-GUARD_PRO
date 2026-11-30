# SHADOW GUARD PRO - Android/Kivy edition
# Defensive helper only. "No known threat" is not proof a URL is safe.

import json
import re
import string
import secrets
import threading
import urllib.parse
import urllib.request
import ipaddress
from datetime import datetime
from urllib.parse import urlparse

from kivy.app import App
from kivy.clock import Clock
from kivy.core.clipboard import Clipboard
from kivy.metrics import dp
from kivy.utils import get_color_from_hex
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.checkbox import CheckBox
from kivy.graphics import Color, Rectangle

try:
    import arabic_reshaper
    from bidi.algorithm import get_display
    ARABIC_SUPPORT = True
except Exception:
    ARABIC_SUPPORT = False

BG = "#080B0A"
PANEL = "#111A15"
GREEN = "#35E88B"
WHITE = "#FFFFFF"
GRAY = "#A0AAA4"
RED = "#FF5555"
YELLOW = "#F0B84B"

CHECKS = [
    ("استخدم كلمة مرور مختلفة لكل حساب", "Use a unique password for every account"),
    ("فعّل المصادقة الثنائية", "Enable two-factor authentication"),
    ("أمّن بريد الاسترداد", "Secure your recovery email"),
    ("حدّث رقم هاتف الاسترداد", "Update your recovery phone"),
    ("راجع الأجهزة المسجّلة", "Review signed-in devices"),
    ("فعّل إشعارات الأمان", "Enable security notifications"),
]

def shape_arabic(text):
    if not ARABIC_SUPPORT:
        return text
    try:
        return get_display(arabic_reshaper.reshape(text))
    except Exception:
        return text

class ShadowGuardApp(App):
    def build(self):
        self.title = "SHADOW GUARD PRO"
        self.lang = "ar"
        self.results = []
        self.api_key = ""
        self.root_box = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(8))
        with self.root_box.canvas.before:
            Color(*get_color_from_hex(BG))
            self.bg_rect = Rectangle(pos=self.root_box.pos, size=self.root_box.size)
        self.root_box.bind(pos=self.update_bg, size=self.update_bg)
        self.dashboard()
        return self.root_box

    def update_bg(self, *_):
        self.bg_rect.pos = self.root_box.pos
        self.bg_rect.size = self.root_box.size

    def tr(self, ar, en):
        return shape_arabic(ar) if self.lang == "ar" else en

    def clear(self):
        self.root_box.clear_widgets()

    def make_label(self, text, size=15, color=WHITE, height=dp(42), bold=False):
        lbl = Label(
            text=text, size_hint_y=None, height=height, font_size=sp(size),
            color=get_color_from_hex(color), bold=bold,
            halign="right" if self.lang == "ar" else "left",
            valign="middle"
        )
        lbl.bind(size=lambda obj, val: setattr(obj, "text_size", (val[0] - dp(8), None)))
        return lbl

    def make_button(self, text, callback, color=GREEN):
        btn = Button(
            text=text, size_hint_y=None, height=dp(48),
            background_normal="", background_down="",
            background_color=get_color_from_hex(PANEL),
            color=get_color_from_hex(color), bold=True, font_size=dp(14)
        )
        btn.bind(on_release=lambda *_: callback())
        return btn

    def make_input(self, hint, password=False, multiline=False):
        return TextInput(
            hint_text=hint, password=password, multiline=multiline,
            size_hint_y=None, height=dp(48), padding=[dp(10), dp(12)],
            background_normal="", background_active="",
            background_color=get_color_from_hex(PANEL),
            foreground_color=get_color_from_hex(WHITE),
            hint_text_color=get_color_from_hex(GRAY),
            cursor_color=get_color_from_hex(GREEN), font_size=dp(15)
        )

    def page(self, title_ar, title_en, sub_ar, sub_en):
        self.clear()
        top = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(6))
        top.add_widget(self.make_label("SHADOW GUARD PRO", 16, GREEN, dp(48), True))
        top.add_widget(self.make_button("EN" if self.lang == "ar" else "عربي", self.toggle_language, YELLOW))
        self.root_box.add_widget(top)
        self.root_box.add_widget(self.make_label(self.tr(title_ar, title_en), 20, GREEN, dp(44), True))
        self.root_box.add_widget(self.make_label(self.tr(sub_ar, sub_en), 12, GRAY, dp(48)))
        self.body = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(9), padding=[0, dp(4)])
        self.body.bind(minimum_height=self.body.setter("height"))
        scroll = ScrollView()
        scroll.add_widget(self.body)
        self.root_box.add_widget(scroll)
        nav = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(5))
        nav.add_widget(self.make_button(self.tr("الرئيسية", "Home"), self.dashboard))
        nav.add_widget(self.make_button(self.tr("فحص رابط", "URL Scan"), self.scanner))
        nav.add_widget(self.make_button(self.tr("الأدوات", "Tools"), self.tools))
        self.root_box.add_widget(nav)

    def toggle_language(self):
        self.lang = "en" if self.lang == "ar" else "ar"
        self.dashboard()

    def dashboard(self):
        self.page("مركز الحماية", "SECURITY CENTER",
                  "أدوات مساعدة للأمان الشخصي", "PERSONAL SECURITY TOOLS")
        self.body.add_widget(self.make_label(self.tr("مرحباً بك في مركز الحماية", "WELCOME TO YOUR SECURITY CENTER"), 17, WHITE, dp(55), True))
        self.body.add_widget(self.make_button(self.tr("فحص قوة كلمة المرور", "Password strength checker"), self.password_checker))
        self.body.add_widget(self.make_button(self.tr("توليد كلمة مرور", "Password generator"), self.generator))
        self.body.add_widget(self.make_button(self.tr("فحص الروابط", "URL scanner"), self.scanner))
        self.body.add_widget(self.make_button(self.tr("حماية الحسابات", "Account protection"), self.account_protection))
        self.body.add_widget(self.make_button(self.tr("حفظ التقرير", "Save report"), self.save_report))
        self.body.add_widget(self.make_label(self.tr("حالة النظام: جاهز", "SYSTEM STATUS: READY"), 14, GREEN, dp(42), True))
        if not ARABIC_SUPPORT and self.lang == "ar":
            self.body.add_widget(self.make_label("ملاحظة: لتحسين اتصال الحروف العربية، راجع ملف README.", 11, YELLOW, dp(45)))

    def tools(self):
        self.page("الأدوات", "TOOLS", "اختر الأداة", "Choose a tool")
        for ar, en, fn in [
            ("فحص قوة كلمة المرور", "Password checker", self.password_checker),
            ("توليد كلمة مرور", "Password generator", self.generator),
            ("حماية الحسابات", "Account protection", self.account_protection),
            ("حفظ التقرير", "Save report", self.save_report),
        ]:
            self.body.add_widget(self.make_button(self.tr(ar, en), fn))

    def password_checker(self):
        self.page("فحص قوة كلمة المرور", "PASSWORD SECURITY",
                  "أدخل كلمة اختبارية فقط. لا تدخل كلمة مرور حقيقية.", "Enter a test password only. Never enter a real password.")
        entry = self.make_input(self.tr("كلمة اختبارية", "Test password"), password=True)
        self.body.add_widget(entry)
        output = self.make_label("", 15, GREEN, dp(65), True)
        self.body.add_widget(output)

        def check():
            password = entry.text
            if not password:
                output.text = self.tr("أدخل كلمة اختبارية أولاً", "Enter a test password first")
                output.color = get_color_from_hex(YELLOW)
                return
            score = 0
            if len(password) >= 12: score += 20
            if len(password) >= 16: score += 10
            if re.search(r"[A-Z]", password): score += 15
            if re.search(r"[a-z]", password): score += 15
            if re.search(r"[0-9]", password): score += 15
            if re.search(r"[^a-zA-Z0-9]", password): score += 25
            if password.lower() in ["123456", "password", "qwerty", "admin"]:
                score = 0
            score = min(score, 100)
            status = "قوية" if score >= 80 else ("متوسطة" if score >= 50 else "ضعيفة")
            status_en = "STRONG" if score >= 80 else ("MEDIUM" if score >= 50 else "WEAK")
            output.text = self.tr(f"النتيجة: {score}/100 — {status}", f"SCORE: {score}/100 — {status_en}")
            self.results.append({"type": "Password test", "score": score, "status": status_en})
        self.body.add_widget(self.make_button(self.tr("افحص القوة", "CHECK STRENGTH"), check))

    def generator(self):
        self.page("مولّد كلمات المرور", "PASSWORD GENERATOR",
                  "أنشئ كلمة مرور عشوائية قوية", "Generate a random strong password")
        output = self.make_input(self.tr("ستظهر كلمة المرور هنا", "Password will appear here"))
        self.body.add_widget(output)

        def generate():
            chars = string.ascii_letters + string.digits + "!@#$%&*"
            items = [secrets.choice(string.ascii_lowercase),
                     secrets.choice(string.ascii_uppercase),
                     secrets.choice(string.digits),
                     secrets.choice("!@#$%&*")]
            items += [secrets.choice(chars) for _ in range(20)]
            secrets.SystemRandom().shuffle(items)
            output.text = "".join(items)
            self.results.append({"type": "Generated password", "date": datetime.now().isoformat()})
        def copy():
            if output.text:
                Clipboard.copy(output.text)
        self.body.add_widget(self.make_button(self.tr("توليد", "GENERATE"), generate))
        self.body.add_widget(self.make_button(self.tr("نسخ", "COPY"), copy))

    def validate_url(self, value):
        value = value.strip()
        if not value:
            raise ValueError("الرابط فارغ" if self.lang == "ar" else "URL is empty")
        if any(ord(c) < 32 or c.isspace() for c in value):
            raise ValueError("الرابط يحتوي مسافات أو رموز غير صالحة" if self.lang == "ar" else "URL contains spaces or control characters")
        if not re.match(r"^https?://", value, re.I):
            value = "https://" + value
        parsed = urlparse(value)
        if parsed.scheme not in ("http", "https") or not parsed.hostname:
            raise ValueError("رابط غير صالح" if self.lang == "ar" else "Invalid URL")
        if parsed.username or parsed.password:
            raise ValueError("الرابط يحتوي بيانات دخول" if self.lang == "ar" else "URL contains embedded credentials")
        _ = parsed.port
        return value, parsed

    def local_analysis(self, url, parsed):
        warnings = []
        host = parsed.hostname.lower()
        if parsed.scheme != "https": warnings.append("الاتصال ليس HTTPS" if self.lang == "ar" else "No HTTPS encryption")
        if len(url) > 120: warnings.append("الرابط طويل بشكل غير معتاد" if self.lang == "ar" else "Unusually long URL")
        if "@" in parsed.netloc: warnings.append("وجود رمز @ في العنوان" if self.lang == "ar" else "Unexpected @ symbol")
        if host.startswith("xn--") or ".xn--" in host: warnings.append("اسم نطاق دولي مشفّر" if self.lang == "ar" else "Internationalized domain")
        try:
            ipaddress.ip_address(host)
            warnings.append("الموقع يستخدم عنوان IP مباشرة" if self.lang == "ar" else "Uses an IP address")
        except ValueError:
            pass
        if host in ["bit.ly", "tinyurl.com", "t.co"]: warnings.append("رابط مختصر يخفي الوجهة" if self.lang == "ar" else "Shortened URL")
        if any(word in url.lower() for word in ["verify", "password", "account", "free-gift", "signin"]):
            warnings.append("كلمات قد تُستخدم في روابط التصيّد" if self.lang == "ar" else "Potentially sensitive keywords")
        return warnings

    def urlhaus_lookup(self, url, api_key):
        if not api_key.strip():
            return "NO_API_KEY"
        data = urllib.parse.urlencode({"url": url}).encode("utf-8")
        req = urllib.request.Request(
            "https://urlhaus-api.abuse.ch/v1/url/", data=data,
            headers={"Auth-Key": api_key.strip(), "User-Agent": "ShadowGuard/3.0"},
            method="POST"
        )
        with urllib.request.urlopen(req, timeout=15) as response:
            payload = json.loads(response.read().decode("utf-8"))
        status = payload.get("query_status")
        if status == "ok": return "MALICIOUS"
        if status == "no_results": return "NOT_LISTED"
        return "API_ERROR"

    def scanner(self):
        self.page("فاحص الروابط", "URL SCANNER",
                  "افحص الروابط المشبوهة. لا تفتح الرابط أثناء الفحص.", "Check suspicious URLs. Do not open the URL while scanning.")
        entry = self.make_input(self.tr("الصق الرابط هنا", "Paste URL here"))
        self.body.add_widget(entry)
        key_input = self.make_input(self.tr("مفتاح URLhaus (اختياري)", "URLhaus API key (optional)"), password=True)
        self.body.add_widget(key_input)
        self.body.add_widget(self.make_label(self.tr("إذا لم تضع مفتاحاً، سيعمل التحليل المحلي فقط.", "Without a key, only local checks will run."), 11, GRAY, dp(44)))
        output = self.make_label(self.tr("بانتظار الرابط...", "WAITING FOR URL..."), 13, GRAY, dp(180))
        self.body.add_widget(output)
        scan_btn = self.make_button(self.tr("افحص الرابط", "SCAN URL"), lambda: None)
        self.body.add_widget(scan_btn)

        def scan(*_):
            try:
                url, parsed = self.validate_url(entry.text)
            except Exception as exc:
                output.text = str(exc)
                output.color = get_color_from_hex(RED)
                return
            warnings = self.local_analysis(url, parsed)
            host = parsed.hostname
            api_key = key_input.text.strip()
            output.text = self.tr("جاري الفحص...", "SCANNING...")
            scan_btn.disabled = True

            def worker():
                try:
                    result = self.urlhaus_lookup(url, api_key)
                    if result == "MALICIOUS":
                        verdict = "MALICIOUS"
                    elif result == "NOT_LISTED":
                        verdict = "SUSPICIOUS" if warnings else "NOT_LISTED"
                    elif result == "NO_API_KEY":
                        verdict = "SUSPICIOUS" if warnings else "INCONCLUSIVE"
                    else:
                        verdict = "INCONCLUSIVE"
                except Exception:
                    verdict = "INCONCLUSIVE"
                Clock.schedule_once(lambda dt: finish(verdict, warnings, host), 0)

            def finish(verdict, warnings, host):
                if verdict == "MALICIOUS":
                    title = self.tr("خطر — تم العثور على تهديد", "DANGEROUS — THREAT DETECTED")
                    detail = self.tr("قاعدة URLhaus أدرجت هذا الرابط.", "URLhaus lists this URL.")
                    color = RED
                elif verdict == "SUSPICIOUS":
                    title = self.tr("مشبوه — تحذير", "SUSPICIOUS — WARNING")
                    detail = self.tr("ظهرت مؤشرات تحذيرية محلية.", "Local warning indicators were detected.")
                    color = YELLOW
                elif verdict == "NOT_LISTED":
                    title = self.tr("لا يوجد تهديد معروف في URLhaus", "NO KNOWN THREAT IN URLHAUS")
                    detail = self.tr("لم يظهر تطابق في قاعدة URLhaus فقط.", "No match was found in URLhaus only.")
                    color = GREEN
                else:
                    title = self.tr("النتيجة غير حاسمة", "INCONCLUSIVE")
                    detail = self.tr("تعذّر تأكيد حالة الرابط من قاعدة التهديدات.", "Could not confirm the URL against threat intelligence.")
                    color = YELLOW
                lines = [title, "DOMAIN: " + host, detail]
                if warnings:
                    lines.append(self.tr("تحذيرات محلية:", "LOCAL WARNINGS:"))
                    lines.extend(["• " + x for x in warnings])
                lines.append(self.tr("تنبيه: هذه النتيجة لا تضمن أن الموقع آمن.", "IMPORTANT: This result does not guarantee the site is safe."))
                output.text = "\n".join(lines)
                output.color = get_color_from_hex(color)
                self.results.append({"type": "URL scan", "domain": host, "verdict": verdict,
                                     "warnings": warnings, "date": datetime.now().isoformat()})
                scan_btn.disabled = False
            threading.Thread(target=worker, daemon=True).start()

        scan_btn.bind(on_release=scan)

    def account_protection(self):
        self.page("حماية الحسابات", "ACCOUNT PROTECTION",
                  "راجع إعدادات أمان حساباتك", "Review your account security settings")
        self.check_vars = []
        for ar, en in CHECKS:
            row = BoxLayout(size_hint_y=None, height=dp(52), spacing=dp(8))
            cb = CheckBox(size_hint_x=None, width=dp(48), color=get_color_from_hex(GREEN))
            row.add_widget(cb)
            row.add_widget(self.make_label(self.tr(ar, en), 13, WHITE, dp(48)))
            self.body.add_widget(row)
            self.check_vars.append(cb)
        output = self.make_label("", 14, GREEN, dp(44), True)
        self.body.add_widget(output)
        def review():
            count = sum(1 for cb in self.check_vars if cb.active)
            output.text = self.tr(f"المكتمل: {count}/6", f"COMPLETED: {count}/6")
            self.results.append({"type": "Account checklist", "completed": count, "total": 6})
        self.body.add_widget(self.make_button(self.tr("راجع الأمان", "REVIEW SECURITY"), review))

    def save_report(self):
        if not self.results:
            self.page("التقارير", "REPORTS", "لا توجد نتائج للحفظ بعد", "No results to save yet")
            self.body.add_widget(self.make_label(self.tr("نفّذ فحصاً أولاً ثم احفظ التقرير.", "Run a check first, then save a report."), 14, GRAY, dp(60)))
            return
        report = {
            "application": "SHADOW GUARD PRO",
            "version": "3.0-Android",
            "date": datetime.now().isoformat(),
            "results": self.results
        }
        path = os.path.join(self.user_data_dir, "shadow_guard_report.json")
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(report, f, indent=2, ensure_ascii=False)
            self.page("تم حفظ التقرير", "REPORT SAVED", "حُفظ التقرير داخل بيانات التطبيق", "Report saved in app storage")
            self.body.add_widget(self.make_label(self.tr("اسم الملف: shadow_guard_report.json", "File: shadow_guard_report.json"), 13, GREEN, dp(55)))
            self.body.add_widget(self.make_label(self.tr("المسار:", "Location:") + "\n" + path, 10, GRAY, dp(90)))
        except Exception:
            self.page("خطأ", "ERROR", "تعذّر حفظ التقرير", "Could not save report")

def sp(value):
    return dp(value)

if __name__ == "__main__":
    ShadowGuardApp().run()
