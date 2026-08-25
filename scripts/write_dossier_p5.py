html_content = '''
<div class="pbreak"></div>

<!-- PAGE 9: PART 14, 15 & 16 -->
<div class="section">
  <h2>14. لوحة التحكم التفاعلية للمستخدم (Interactive Dashboard Overview)</h2>
  
  <table class="tbl">
    <thead>
      <tr><th>الصفحة / الشاشة</th><th>ما يراه المستخدم (What User Sees)</th><th>ما يستطيع فعله (Can Do)</th><th>ما لا يستطيع فعله (Cannot Do)</th></tr>
    </thead>
    <tbody>
      <tr><td><strong>Control Center (الرئيسية)</strong></td><td>حالة النظام، مقاييس الأداء، الرسم البياني، ومفتاح الأمان.</td><td>تفعيل/تعطيل الإيقاف الطارئ (Kill Switch).</td><td>لا يمكنه تجاوز قيود محرك المخاطر.</td></tr>
      <tr><td><strong>Credentials Vault (الخزنة)</strong></td><td>قائمة الوسطاء والمفاتيح المقنعة (<span class="mono">pk_live_****</span>).</td><td>إضافة وتحديث المفاتيح واختبار الاتصال.</td><td>لا يمكنه رؤية المفاتيح الأصلية الصريحة.</td></tr>
      <tr><td><strong>Strategies & AI Debate</strong></td><td>آراء الوكلاء ودرجة الثقة وبيئة السوق الحالية.</td><td>تعديل عتبة الثقة واختيار الاستراتيجية.</td><td>لا يمكنه إجبار وكيل على تغيير رأيه الإحصائي.</td></tr>
      <tr><td><strong>Portfolio & Positions</strong></td><td>المراكز المفتوحة، الأرباح/الخسائر، والأوامر السابقة.</td><td>إغلاق مركز يدوياً بطلب معتمد.</td><td>لا يمكنه تعديل أسعار التنفيذ السابقة.</td></tr>
      <tr><td><strong>System Health & Logs</strong></td><td>سجلات النظام والـ API واستهلاك الذاكرة وقواعد البيانات.</td><td>تصفح وتحميل سجلات التدقيق والأخطاء.</td><td>لا يمكنه حذف سجلات التدقيق المحفوظة.</td></tr>
    </tbody>
  </table>
</div>

<div class="section">
  <h2>15. مصفوفة الصلاحيات والأدوار (User Roles & Permissions Matrix)</h2>
  <table class="tbl">
    <thead>
      <tr><th>الدور (Role)</th><th>عرض البيانات (View)</th><th>إضافة/تعديل (Modify)</th><th>تنفيذ الأوامر (Execute)</th><th>التحكم بالمخاطر (Risk)</th><th>إدارة الخزنة (Vault)</th></tr>
    </thead>
    <tbody>
      <tr><td><strong>ADMIN (المدير العام)</strong></td><td><span class="badge badge-impl">مسموح</span></td><td><span class="badge badge-impl">مسموح</span></td><td><span class="badge badge-impl">مسموح (Gated)</span></td><td><span class="badge badge-impl">كامل الصلاحية</span></td><td><span class="badge badge-impl">كامل الصلاحية</span></td></tr>
      <tr><td><strong>RISK MANAGER (مدير المخاطر)</strong></td><td><span class="badge badge-impl">مسموح</span></td><td><span class="badge badge-part">تعديل القيود فقط</span></td><td><span class="badge badge-lock">تجميد وإلغاء فقط</span></td><td><span class="badge badge-impl">مفتاح الإيقاف الطارئ</span></td><td><span class="badge badge-none">حظر الوصول</span></td></tr>
      <tr><td><strong>TRADER (المتداول)</strong></td><td><span class="badge badge-impl">مسموح</span></td><td><span class="badge badge-part">اقتراح صفقات</span></td><td><span class="badge badge-impl">تنفيذ ورقي فقط</span></td><td><span class="badge badge-none">لا يملك تعديل</span></td><td><span class="badge badge-none">حظر الوصول</span></td></tr>
      <tr><td><strong>ANALYST (المحلل المالي)</strong></td><td><span class="badge badge-impl">مسموح</span></td><td><span class="badge badge-none">قراءة فقط</span></td><td><span class="badge badge-none">محظور</span></td><td><span class="badge badge-none">محظور</span></td><td><span class="badge badge-none">محظور</span></td></tr>
      <tr><td><strong>VIEWER (المستثمر/المشاهد)</strong></td><td><span class="badge badge-impl">عرض التقارير</span></td><td><span class="badge badge-none">قراءة فقط</span></td><td><span class="badge badge-none">محظور</span></td><td><span class="badge badge-none">محظور</span></td><td><span class="badge badge-none">محظور</span></td></tr>
    </tbody>
  </table>
</div>

<!-- PAGE 10: PART 17 & 18 -->
<div class="section">
  <h2>16. الأمان السيبراني وخزنة المفاتيح (Security Architecture & Secret Vault)</h2>
  
  <div class="card card-success">
    <strong>الضوابط الأمنية الصارمة المطبقة في النظام (Zero-Trust Security Controls):</strong><br/>
    • <strong>تشفير AES-256-GCM:</strong> تخزين مفاتيح الوسطاء بنصوص مشفرة مع Nonce عشوائي بطول 12 بايت ومفتاح تشفير سري.<br/>
    • <strong>قناع المفاتيح (Masked Zero-Trust):</strong> استجابات الـ API ترجع المفاتيح مقنعة (<span class="mono">pk_live_********abcd</span>) لحمايتها من متطفلي المتصفح.<br/>
    • <strong>عزل الذكاء الاصطناعي (AI Zero-Key Access):</strong> لا تمر أي مفاتيح اعتماد في سياق Prompt لنماذج الذكاء الاصطناعي.<br/>
    • <strong>مصادقة JWT المشفرة:</strong> حماية كافة مسارات الـ Backend برؤوس Authorization وخوارزمية HS256 مع انتهاء صلاحية محدد.
  </div>
</div>

<div class="section">
  <h2>17. محولات الوسطاء والتنفيذ المالي (Broker Adapters & Execution)</h2>
  <table class="tbl">
    <thead>
      <tr><th>الوسيط (Broker)</th><th>ملف المحول</th><th>Paper / Demo</th><th>Live Trading</th><th>إلغاء الأوامر والمراكز</th><th>الحالة الفعلية (Status)</th></tr>
    </thead>
    <tbody>
      <tr><td><strong>Alpaca Markets</strong></td><td><span class="mono">execution/brokers/alpaca.py</span></td><td>مدعوم بالكامل</td><td>مهيأ ومقفل بصمام الأمان</td><td>مدعوم بالكامل</td><td><span class="badge badge-impl">READY FOR PAPER</span></td></tr>
      <tr><td><strong>Binance (Crypto)</strong></td><td><span class="mono">execution/brokers/binance.py</span></td><td>مدعوم (Testnet)</td><td>مهيأ ومقفل بصمام الأمان</td><td>مدعوم بالكامل</td><td><span class="badge badge-impl">TESTNET VERIFIED</span></td></tr>
      <tr><td><strong>Interactive Brokers</strong></td><td><span class="mono">execution/brokers/ibkr.py</span></td><td>مدعوم (Gateway)</td><td>يتطلب TWS Gateway نشط</td><td>مدعوم جزئياً</td><td><span class="badge badge-part">GATEWAY REQUIRED</span></td></tr>
      <tr><td><strong>OANDA (Forex)</strong></td><td><span class="mono">execution/brokers/oanda.py</span></td><td>مدعوم (Practice)</td><td>مهيأ ومقفل</td><td>مدعوم</td><td><span class="badge badge-nodeploy">PRACTICE READY</span></td></tr>
    </tbody>
  </table>
</div>
'''

with open('build_master_investment_dossier.html', 'a', encoding='utf-8') as f:
    f.write(html_content)

print("Part 5: Parts 14-18 appended")
