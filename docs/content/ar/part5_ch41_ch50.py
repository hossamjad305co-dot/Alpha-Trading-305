# Alpha Trading 305 - Part 5: Chapters 41 to 50 (Arabic)

CHAPTERS = [
    {
        "id": "ch41",
        "num": "41",
        "title": "هيكلية شجرة الكود البرمجي وتنظيم المستودع (Codebase Structure)",
        "sections": [
            {
                "num": "41.1",
                "title": "التصميم القائم على النطاق والفصل المعماري النظيف",
                "content": """
<p>تتبع شجرة الملفات مبادئ التصميم النظيف وتفصل بين الخدمات المستقلة بدقة:</p>
<pre><code>alpha-trading-305/
├── api/                   # واجهات REST و WebSockets عبر FastAPI
├── agents/                # سرب وكلاء التفكير والتحليل الذكي (Macro, Tech, Sent, Fund, Devil)
├── consensus/             # محرك التوافق متعدد النماذج (Claude, GPT, Gemini, DeepSeek)
├── quant/                 # النماذج الكمية، المؤشرات، ومحرك كشف النظام السوقي (HMM)
├── risk/                  # محرك إدارة المخاطر الحتمي الصارم (Pre-Trade Risk Gate)
├── execution/             # إدارة الأوامر، خوارزميات TWAP/VWAP ومحولات الوسطاء
├── memory/                # الذاكرة الشعاعية وتشريح الصفقات السابقة (Qdrant)
├── ingestion/             # استقبال وتوحيد بث بيانات الأسواق المباشرة
├── workflows/             # مسارات سير العمل والأتمتة في n8n
├── tests/                 # اختبارات الوحدة والتكامل وإعادة التشغيل التاريخي
├── docker/                # إعدادات الحاويات والشبكات المعزولة
└── docs/                  # الوثائق والمخططات المعمارية الرسمية
</code></pre>
"""
            }
        ]
    },
    {
        "id": "ch42",
        "num": "42",
        "title": "تصميم واجهات البرمجة ومواصفات OpenAPI 3.1 (API Design)",
        "sections": [
            {
                "num": "42.1",
                "title": "نقاط النهاية وقنوات البث المباشر",
                "content": """
<table>
    <thead>
        <tr>
            <th>نقطة النهاية</th>
            <th>البروتوكول</th>
            <th>مستوى الصلاحية</th>
            <th>الوظيفة والبيانات</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td><code>/api/v1/trade/propose</code></td>
            <td>POST (REST)</td>
            <td>مشغل / وكيل</td>
            <td>إرسال مقترح صفقة لفحص المخاطر.</td>
        </tr>
        <tr>
            <td><code>/api/v1/risk/evaluate</code></td>
            <td>POST (REST)</td>
            <td>داخلي</td>
            <td>إجراء الفحص الحتمي المسبق على الأمر.</td>
        </tr>
        <tr>
            <td><code>/api/v1/orders/{id}/cancel</code></td>
            <td>POST (REST)</td>
            <td>مشغل</td>
            <td>إلغاء أمر نشط لدى الوسيط.</td>
        </tr>
        <tr>
            <td><code>/api/v1/system/killswitch</code></td>
            <td>POST (REST)</td>
            <td>مسؤول (مصادقة مزدوجة)</td>
            <td>إيقاف طارئ وتصفية فورية لجميع المراكز.</td>
        </tr>
        <tr>
            <td><code>/ws/v1/telemetry</code></td>
            <td>WebSocket</td>
            <td>مصادقة JWT</td>
            <td>بث مباشر لبيانات الأداء والمراكز المفتوحة.</td>
        </tr>
    </tbody>
</table>
"""
            }
        ]
    },
    {
        "id": "ch43",
        "num": "43",
        "title": "صلاحيات الأمان والتحكم في الوصول (Security Permissions & RBAC)",
        "sections": [
            {
                "num": "43.1",
                "title": "مصفوفة الأدوار ومبدأ الحد الأدنى من الصلاحيات",
                "content": """
<p>تنقسم صلاحيات المستخدمين إلى أربعة مستويات محكمة:</p>
<ul>
    <li><strong>المسؤول (Admin):</strong> تحكم كامل، وإدارة المفاتيح، وتفعيل مفتاح الإيقاف الطارئ، ويتطلب مصادقة بأجهزة صلبة 2FA (FIDO2).</li>
    <li><strong>المشغل (Operator):</strong> مراجعة الصفقات والموافقة عليها والتنفيذ اليدوي ومتابعة الشاشات.</li>
    <li><strong>المدقق (Auditor):</strong> قراءة فقط لسجلات الصفقات ودفاتر الأستاذ المشفرة وتقارير المخاطر.</li>
    <li><strong>الخدمات المؤتمتة (Service Worker):</strong> رموز آلية ذات صلاحيات مقيدة ومحددة بدقة.</li>
</ul>
"""
            }
        ]
    },
    {
        "id": "ch44",
        "num": "44",
        "title": "أبحاث المستودعات مفتوحة المصدر والامتثال القانوني (Research)",
        "sections": [
            {
                "num": "44.1",
                "title": "التحليل المقارن للمستودعات السبعة المرجعية",
                "content": """
<p>تم تقييم 7 مستودعات مرجعية للتأكد من الامتثال التام للتراخيص وحقوق الملكية الفكرية، حيث أُعيدت كتابة المفاهيم المعمارية المفيدة في بيئة نظيفة (Clean Room) بترخيص مستقل متوافق.</p>
"""
            }
        ]
    },
    {
        "id": "ch45",
        "num": "45",
        "title": "أمثلة الكود البرمجي للتنفيذ الفعلي (Implementation Examples)",
        "sections": [
            {
                "num": "45.1",
                "title": "الكود البرمجي لمحرك إدارة المخاطر الحتمي",
                "content": """
<p>يوضح المثال البرمجي التالي منطق الفحص الحتمي الصارم في بيئة Python 3.14:</p>
<pre><code># مثال تطبيقي — يتطلب الاختبار في بيئة تجريبية (Staging)
from pydantic import BaseModel, Field
from decimal import Decimal
from typing import Optional

class TradeProposal(BaseModel):
    symbol: str
    side: str = Field(..., pattern="^(BUY|SELL)$")
    quantity: Decimal = Field(..., gt=0)
    price: Decimal = Field(..., gt=0)
    strategy_id: str
    confidence_score: float = Field(..., ge=0.0, le=1.0)

class RiskEvaluationResult(BaseModel):
    approved: bool
    adjusted_quantity: Decimal
    rejection_reason: Optional[str] = None
    risk_score: float

class DeterministicRiskEngine:
    def __init__(self, max_daily_drawdown: float = 0.025, max_position_pct: float = 0.05):
        self.max_daily_drawdown = max_daily_drawdown
        self.max_position_pct = max_position_pct
        self.is_killswitch_active = False

    def evaluate(self, proposal: TradeProposal, equity: Decimal, current_dd: float) -> RiskEvaluationResult:
        if self.is_killswitch_active:
            return RiskEvaluationResult(approved=False, adjusted_quantity=Decimal(0), rejection_reason="مفتاح الإيقاف الطارئ مفعل", risk_score=1.0)
        
        if current_dd &gt;= self.max_daily_drawdown:
            return RiskEvaluationResult(approved=False, adjusted_quantity=Decimal(0), rejection_reason="تم بلوغ سقف الخسارة اليومية", risk_score=1.0)
        
        max_val = equity * Decimal(str(self.max_position_pct))
        trade_val = proposal.quantity * proposal.price
        adj_qty = proposal.quantity
        if trade_val &gt; max_val:
            adj_qty = max_val / proposal.price
            
        return RiskEvaluationResult(approved=True, adjusted_quantity=adj_qty, risk_score=1.0 - proposal.confidence_score)
</code></pre>
"""
            }
        ]
    },
    {
        "id": "ch46",
        "num": "46",
        "title": "قائمة التحقق الأمنية الشاملة (Security Checklist)",
        "sections": [
            {
                "num": "46.1",
                "title": "ضوابط التحقق الإلزامية قبل الإطلاق",
                "content": """
<table>
    <thead>
        <tr>
            <th>فئة الأمان</th>
            <th>بند التحقق الأمني</th>
            <th>المستوى الإلزامي</th>
            <th>طريقة التحقق الميداني</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td><strong>مفاتيح API</strong></td>
            <td>تعطيل صلاحيات السحب بشكل دائم على جميع الحسابات</td>
            <td>إلزامي وحتمي</td>
            <td>مراجعة وتوثيق صلاحيات المفاتيح في البورصات.</td>
        </tr>
        <tr>
            <td><strong>البيانات السرية</strong></td>
            <td>خلو مستودع الكود والسجلات من أي كلمات سر</td>
            <td>إلزامي</td>
            <td>فحص مؤتمت عبر TruffleHog و Gitleaks.</td>
        </tr>
        <tr>
            <td><strong>الشبكة</strong></td>
            <td>تفعيل جدار الحماية وقصر المنافذ على 80 و 443</td>
            <td>إلزامي</td>
            <td>فحص الثغرات الخارجي عبر Nmap.</td>
        </tr>
        <tr>
            <td><strong>بوابة المخاطر</strong></td>
            <td>استحالة تجاوز فحص المخاطر برمجياً عبر API</td>
            <td>إلزامي</td>
            <td>اختبارات الوحدة للتأكد من الإلغاء القسري للأوامر المخالفة.</td>
        </tr>
    </tbody>
</table>
"""
            }
        ]
    },
    {
        "id": "ch47",
        "num": "47",
        "title": "قائمة التحقق للتشغيل الميداني وبوابات رأس المال (Go-Live Checklist)",
        "sections": [
            {
                "num": "47.1",
                "title": "بوابات التوسع المالي المتدرجة",
                "content": """
<ol>
    <li><strong>البوابة 1 (الاختبارات الرجعية):</strong> تغطية &gt; 90% ونسبة شارب &ge; 2.0 عبر 5 سنوات من البيانات.</li>
    <li><strong>البوابة 2 (التداول الورقي التجريبي):</strong> 30 يوماً من التداول الورقي المتواصل دون أخطاء وانزلاق سعري &lt; 2 bps.</li>
    <li><strong>البوابة 3 (الإطلاق التجريبي المصغر):</strong> تشغيل حي بـ 5% من رأس المال المستهدف لمدة 14 يوماً للتحقق من سرعة التنفيذ.</li>
    <li><strong>البوابة 4 (الإنتاج الكامل):</strong> التوسع التدريجي لرأس المال حتى بلوغ السعة المستهدفة مع تقييم يومي مستمر.</li>
</ol>
"""
            }
        ]
    },
    {
        "id": "ch48",
        "num": "48",
        "title": "سجل المخاطر ومصفوفة الحماية المؤسسية (Risk Register)",
        "sections": [
            {
                "num": "48.1",
                "title": "تصنيف المخاطر واستراتيجيات التخفيف",
                "content": """
<table>
    <thead>
        <tr>
            <th>معرف الخطر</th>
            <th>فئة الخطر</th>
            <th>الوصف والأثر المحتمل</th>
            <th>الاحتمالية / الشدة</th>
            <th>استراتيجية التخفيف والوقاية</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td><strong>RSK-01</strong></td>
            <td>مخاطر النماذج</td>
            <td>توليد فرضية تداول خاطئة نتيجة هلوسة الذكاء الاصطناعي</td>
            <td>متوسطة / عالية</td>
            <td>التوافق متعدد النماذج + بوابة المخاطر الحتمية المسبقة.</td>
        </tr>
        <tr>
            <td><strong>RSK-02</strong></td>
            <td>مخاطر السوق</td>
            <td>انهيار سعري مفاجئ (Flash Crash) يؤدي لتراجع سريع</td>
            <td>منخفضة / حرجة</td>
            <td>تعديل الأحجام بمؤشر التقلب ATR + مفتاح الإيقاف الآلي.</td>
        </tr>
        <tr>
            <td><strong>RSK-03</strong></td>
            <td>مخاطر التنفيذ</td>
            <td>انزلاق سعري مفرط خلال أوقات السيولة المنخفضة</td>
            <td>متوسطة / متوسطة</td>
            <td>خوارزميات التجزئة TWAP/VWAP + مرشحات اتساع الفارق.</td>
        </tr>
        <tr>
            <td><strong>RSK-04</strong></td>
            <td>الأمن السيبراني</td>
            <td>محاولة استغلال مفاتيح API للتداول غير المصرح به</td>
            <td>منخفضة / حرجة</td>
            <td>تعطيل السحب نهائياً + تقييد المفاتيح بعناوين IP الخادم فقط.</td>
        </tr>
    </tbody>
</table>
"""
            }
        ]
    },
    {
        "id": "ch49",
        "num": "49",
        "title": "المعمارية النهائية الموصى بها (Recommended Architecture)",
        "diagram": "01_system_architecture",
        "sections": [
            {
                "num": "49.1",
                "title": "الاندماج المعماري الشامل بين الذكاء الاصطناعي والمخاطر الحتمية",
                "content": """
<p>تحقق المعمارية النهائية لمنصة Alpha Trading 305 التوازن المثالي بين التحليل النوعي المتقدم للأسواق عبر سرب الذكاء الاصطناعي التوافقي، والحماية المالية المطلقة عبر بوابة المخاطر الحتمية، مما يجعلها منصة رائدة للتداول الكمي المؤسسي الموثوق.</p>
"""
            }
        ]
    },
    {
        "id": "ch50",
        "num": "50",
        "title": "الخطة التنفيذية الرئيسية على مدار 12 شهراً (12-Month Plan)",
        "sections": [
            {
                "num": "50.1",
                "title": "المعالم الفصلية ومخرجات التدقيق",
                "content": """
<table>
    <thead>
        <tr>
            <th>الربع / المعلم</th>
            <th>التركيز الهندسي الأساسي</th>
            <th>المخرجات الجوهرية</th>
            <th>معيار اجتياز المراجعة</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td><strong>الربع الأول (الأشهر 1–3)</strong></td>
            <td>البنية التحتية ومحرك المخاطر</td>
            <td>جداول TimescaleDB، وبث الأسعار، وبوابة المخاطر الحتمية.</td>
            <td>اجتياز 100% من اختبارات رفض المخاطر؛ زمن فحص &lt; 5ms.</td>
        </tr>
        <tr>
            <td><strong>الربع الثاني (الأشهر 4–6)</strong></td>
            <td>الاستراتيجيات الكمية والاختبارات</td>
            <td>نموذج كشف النظام HMM، واستراتيجيات الارتداد والكسر، ومحرك Backtest.</td>
            <td>نسبة شارب &ge; 2.0 عبر 5 سنوات من البيانات التاريخية.</td>
        </tr>
        <tr>
            <td><strong>الربع الثالث (الأشهر 7–9)</strong></td>
            <td>سرب الذكاء الاصطناعي والتوافق</td>
            <td>سرب الوكلاء الخمسة، محرك التوافق متعدد النماذج، وقاعدة Qdrant.</td>
            <td>إنتروبيا التوافق &lt; 0.35 على الفرص التاريخية الموثوقة.</td>
        </tr>
        <tr>
            <td><strong>الربع الرابع (الأشهر 10–12)</strong></td>
            <td>الإطلاق الميداني والتوسع</td>
            <td>لوحة Next.js، ومسارات n8n، والتداول الورقي، ثم التداول الحي المصغر.</td>
            <td>30 يوماً تداول ورقي دون انقطاع؛ تقرير أمني خالٍ من الثغرات.</td>
        </tr>
    </tbody>
</table>
"""
            }
        ]
    }
]
