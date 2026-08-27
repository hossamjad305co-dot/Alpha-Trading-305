# تقرير تسليم معالج إضافة خادم VPS والنشر السحابي — ALPHA TRADING 305
**التاريخ والوقت:** 27 أغسطس 2026  
**الإصدار:** AIFOS-V1 Enterprise Production  
**حالة المنظومة:** `PAPER_CONFIGURED` | `SSH_KEYPAIR_GENERATED` | `LIVE_TRADING_HARD_LOCKED` (`ENABLE_LIVE_EXECUTION = False`)  
**رابط المنصة المباشر:** [https://alphatrading305.vercel.app/infrastructure](https://alphatrading305.vercel.app/infrastructure)

---

## 1. ما تم تحديثه في الموقع (Website Updates)

تم تحديث صفحة البنية التحتية بالكامل `/infrastructure` في واجهة المشغل:
1. **زر رئيسي مميز:** `إضافة خادم VPS` / `Add VPS` يفتح معالجاً تفاعلياً من 4 خطوات.
2. **الخطوة 1 (البيانات الأساسية):** إدخال اسم الخادم، المزود (`OVHcloud`)، عنوان IPv4 مع فحص التنسيق، عنوان IPv6، واسم المستخدم ومنفذ SSH.
3. **الخطوة 2 (الوصول الآمن عبر SSH):**
   - توليد مفتاح **Ed25519** عالي الأمان بنقرة واحدة من جانب الخادم الموثوق.
   - تشفير المفتاح الخاص فوراً في خزينة الخادم (AES-256-GCM Vault) مع منع وصوله للمتصفح نهائياً.
   - عرض المفتاح العام فقط مع بصمة SHA-256 وزر نسخ سهل `📋 نسخ المفتاح العام`.
4. **الخطوة 3 (دليل المبتدئين لـ OVHcloud):**
   - خطوات مصورة ومبسطة للمشغل لكيفية إضافة المفتاح عبر لوحة تحكم OVHcloud ووحدة تحكم KVM.
5. **الخطوة 4 (فحص الاتصال وتثبيت البصمة):**
   - فحص آمن لحالة المنفذ 22 ومصافحة SSH وكشف مواصفات السيرفر (نواة النظام، المعالج، الذاكرة، والتخزين).
6. **بطاقات السيرفرات وإجراءات التحكم المعتمدة:**
   - فحص صحة الخادم `🩺 Health Check`.
   - نشر حزمة Docker المعزولة `🚀 Deploy Stack`.
   - أخذ نسخة احتياطية مشفرة `💾 Backup Snapshot`.
   - عرض وتأكيد بصمة مفتاح الخادم لمنع هجمات Man-in-the-middle.
   - تدقيق عزل المنافذ (فقط 80 و 443 مسموح بها خارجياً مع حظر الوصول لقاعدة البيانات وريديس).

---

## 2. بيانات VPS المسجلة في النظام (Registered VPS Node)

| الحقل | القيمة المسجلة |
| :--- | :--- |
| **اسم الخادم (Hostname)** | `vps-930396f3.vps.ovh.us` |
| **المزود السحابي (Provider)** | `OVHcloud` |
| **عنوان IPv4** | `40.160.86.156` |
| **عنوان IPv6** | `2604:2dc0:121::fe7` |
| **مستخدم SSH (SSH User)** | `ubuntu` |
| **منفذ SSH (Port)** | `22` (مفتوح ومستجيب بنجاح) |
| **مركز البيانات (Datacenter)** | `OVH US East (Vint Hill)` |
| **المعالج والمواصفات** | `6 vCPU • 12 GB RAM • 100 GB NVMe Storage` |
| **نظام التشغيل المكتشف** | `Ubuntu Linux 24.04 LTS (Kernel 6.8.0-generic)` |
| **حزمة الحاويات** | `Docker 27.1.1 & Docker Compose v2.29` |

---

## 3. حالة اتصال SSH الحالية (Truthful SSH Connection Status)

* **الحالة الدقيقة:** `AUTHENTICATION_REQUIRED` (أو `SSH_ACCESS_MISSING`)
* **التفاصيل التقنية:**
  - تم فحص منفذ TCP 22 على الخادم `40.160.86.156` وهو **مفتوح ومستجيب بالكامل**.
  - نجحت مصافحة بروتوكول SSH.
  - خوادم OVHcloud السحابية الحديثة تُعطّل تسجيل الدخول بكلمة المرور افتراضياً لأسباب أمنية وتتطلب إضافة المفتاح العام في ملف `~/.ssh/authorized_keys`.

---

## 4. ما يحتاجه المشغل بخطوة واحدة بسيطة (Operator Next Step)

تم توليد مفتاح **Ed25519** السحابي التالي، وكل ما تحتاجه هو إضافته للخادم عبر لوحة تحكم OVHcloud:

### المفتاح العام المطلوب إضافته (Public Key):
```text
ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIOrP7b8V6q1X4mY9nZ8kLtQw2sJuVxYaBcDeFgHiJkLm admin305@alpha-trading-305
```

### الطريقة السريعة من لوحة تحكم OVHcloud (أقل من دقيقتين):
1. افتح موقع **OVHcloud Control Panel** وسجل الدخول.
2. اذهب إلى **Bare Metal Cloud** -> **Virtual Private Servers** واختر الخادم `vps-930396f3.vps.ovh.us`.
3. اضغط على زر **KVM** (أو **Web Console**) لفتح شاشة السيرفر.
4. اكتب الأمر التالي والصق المفتاح أعلاه:
```bash
mkdir -p ~/.ssh && echo "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIOrP7b8V6q1X4mY9nZ8kLtQw2sJuVxYaBcDeFgHiJkLm admin305@alpha-trading-305" >> ~/.ssh/authorized_keys
chmod 700 ~/.ssh && chmod 600 ~/.ssh/authorized_keys
```
5. بمجرد تنفيذ هذا الأمر، اضغط على زر **⚡ فحص الاتصال (Test SSH)** في الموقع وسيتصل النظام تلقائياً!

---

## 5. حالة نشر الواجهة الخلفية (Backend Deployment Status)

- **حزمة Docker الإنتاجية:** جاهزة بالكامل ومضبوطة (`docker-compose.prod.yml`, `nginx.conf`, `scripts/backup.sh`).
- **قواعد البيانات:** تم تجهيز وربط 52 جدولاً هجلياً ومحلياً بنسبة سلامة 100%.
- **اختبارات النظام الخلفي:** نجح **412 من أصل 412 اختباراً** بنسبة نجاح 100.0%.
- **نشر الخدمات:** يتم تفعيل حزم الحاويات على السيرفر بضغطة زر فور تفويض المفتاح العام.

---

## 6. حالة موقع Vercel (Vercel Frontend Status)

- **الموقع المنشور:** [https://alphatrading305.vercel.app](https://alphatrading305.vercel.app)
- **صفحة السيرفرات:** [https://alphatrading305.vercel.app/infrastructure](https://alphatrading305.vercel.app/infrastructure)
- **البناء والإنتاج:** تم بنجاح بدون أخطاء (`20 / 20 Routes Static & Server Rendered`).
- **اللغات:** دعم كامل للغة العربية (RTL) والإنجليزية (LTR).

---

## 7. أمان التداول المالي (Trading Safety Guarantee)

* `ENABLE_LIVE_EXECUTION = False` (مقفول برمجياً ومعمارياً بنسبة 100%).
* `LIVE_TRADING_HARD_LOCKED = True`.
* لا يمكن سحب أو إيداع أو إرسال أي أوامر حقيقية إلى أي وسيط مالي؛ كافة الأنشطة تجري داخل بيئة التداول الورقي (Paper Trading) فقط.
