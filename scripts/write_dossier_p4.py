html_content = '''
<div class="pbreak"></div>

<!-- PAGE 7: PART 10 & 11 -->
<div class="section">
  <h2>10. إدارة المحفظة والأصول المالية (Portfolio Management Architecture)</h2>
  
  <p>يدير النظام المحفظة المالية ككيان موحد يتتبع المراكز والسيولة والتعرض بدقة:</p>
  <div class="grid2">
    <div class="col2">
      <div class="col2-title">المحفظة متعددة الأصول (Multi-Asset Core)</div>
      • <strong>تتبع النقد والمراكز (Cash & Positions):</strong> مراقبة مستمرة للسيولة المتاحة والأرباح غير المحققة (Unrealized P&L).<br/>
      • <strong>إجمالي التعرض (Gross Exposure):</strong> حساب حجم المراكز الإجمالي لضمان عدم تجاوز سقف الرافعة المسموح.<br/>
      • <strong>سجل المعاملات والـ Fills:</strong> تسجيل كل أمر منفذ، سعره، والعمولات المدفوعة في قاعدة البيانات.
    </div>
    <div class="col2">
      <div class="col2-title">القدرات الحالية مقابل التوسعات المستقبلية</div>
      • <strong>الحالة الحالية:</strong> محفظة موحدة متعددة الأصول (Multi-Asset Single Portfolio) بحسابات ورقية.<br/>
      • <strong>التوسع المستقبلي:</strong> إدارة محافظ متعددة مستقلة (Multi-Portfolio Hierarchy) للمستثمرين المتعددين.<br/>
      • <strong>إعادة التوازن (Rebalancing):</strong> مهيأة كإطار عمل برمجي للتوسيع المستقبلي.
    </div>
  </div>
</div>

<div class="section">
  <h2>11. تخصيص الاستراتيجيات والملفات الاستثمارية (Strategy Customization Profiles)</h2>
  
  <table class="tbl">
    <thead>
      <tr><th>الملف الاستثماري (Profile)</th><th>سقف المخاطرة اليومية</th><th>أقصى حجم للمركز</th><th>بيئة السوق المستهدفة</th><th>الحالة التشغيلية</th></tr>
    </thead>
    <tbody>
      <tr><td><strong>Conservative (متحفظ)</strong></td><td>1.0% Max Loss</td><td>2.5% من المحفظة</td><td>Trending Bullish فقط</td><td><span class="badge badge-impl">CONFIGURABLE NOW</span></td></tr>
      <tr><td><strong>Balanced (متوازن - الافتراضي)</strong></td><td>2.0% Max Loss</td><td>5.0% من المحفظة</td><td>Trending & Range</td><td><span class="badge badge-impl">ACTIVE DEFAULT</span></td></tr>
      <tr><td><strong>Aggressive (ديناميكي)</strong></td><td>3.0% Max Loss</td><td>8.0% من المحفظة</td><td>جميع البيئات مع زخم قوي</td><td><span class="badge badge-impl">CONFIGURABLE NOW</span></td></tr>
      <tr><td><strong>Crypto Specialist</strong></td><td>2.5% Max Loss</td><td>4.0% من المحفظة</td><td>أسواق العملات الرقمية 24/7</td><td><span class="badge badge-impl">TESTNET READY</span></td></tr>
      <tr><td><strong>Equity Momentum</strong></td><td>1.5% Max Loss</td><td>5.0% من المحفظة</td><td>أسهم المؤشرات الأمريكية الكبرى</td><td><span class="badge badge-impl">PAPER READY</span></td></tr>
    </tbody>
  </table>
  <div class="card">
    <strong>ما يمكن تخصيصه في الإعدادات حالياً:</strong> رموز الأصول (Symbols)، الأطر الزمنية (Timeframes)، حدود المخاطر (Risk Limits)، عتبة النصاب التوافقي (Quorum Threshold >= 70%)، ووضع التشغيل (Paper/Live).
  </div>
</div>

<!-- PAGE 8: PART 12 & 13 -->
<div class="section">
  <h2>12. استخدام النظام لصندوق استثماري (Hedge Fund / Quant Fund Use Case)</h2>
  
  <div class="card card-warning">
    <strong>تنبيه قانوني ومؤسسي صريح:</strong> مشروع Alpha Trading 305 هو بنية برمجية وتقنية للتداول الكمي (Quantitative Software Infrastructure). ليس صندوقاً استثمارياً مرخصاً أو خاضعاً لهيئة أوراق مالية، ولا يجوز استخدامه لإدارة أموال مستثمرين خارجيين دون ترخيص قانوني وبنية تدقيق محاسبية متكاملة.
  </div>

  <table class="tbl">
    <thead>
      <tr><th>المكون المؤسسي للصندوق</th><th>الحالة في المشروع</th><th>ما هو موجود فعلياً في الكود</th><th>ما يحتاجه النظام ليصبح صالحاً للصناديق</th></tr>
    </thead>
    <tbody>
      <tr><td><strong>Audit Trail & Logs</strong></td><td><span class="badge badge-impl">IMPLEMENTED</span></td><td>سجلات مهيكلة غير قابلة للتعديل لكل أمر وقرار وفحص مخاطر.</td><td>تشفير خارجي WORM للتدقيق المالي.</td></tr>
      <tr><td><strong>Multi-Account Architecture</strong></td><td><span class="badge badge-part">PARTIAL</span></td><td>هيكل جداول الحسابات يدعم معرفات متعددة في DB.</td><td>فصل حسابات المستثمرين بواجهات مخصصة.</td></tr>
      <tr><td><strong>NAV / AUM Calculations</strong></td><td><span class="badge badge-nodeploy">NOT IMPLEMENTED</span></td><td>يتم حساب إجمالي قيمة المحفظة (Portfolio Value) فقط.</td><td>حساب قيمة الوحدة (NAV) والرسوم الإدارية.</td></tr>
      <tr><td><strong>Performance Fees & Hurdle</strong></td><td><span class="badge badge-none">NOT IMPLEMENTED</span></td><td>غير موجود في الكود الحالي.</td><td>برمجة حساب رسوم الأداء و High-Water Mark.</td></tr>
      <tr><td><strong>Investor Statements & Reports</strong></td><td><span class="badge badge-part">PARTIAL</span></td><td>تقارير إغلاق يومية EOD بنظام Markdown/JSON.</td><td>تصدير كشوفات حساب رسمية بصيغة PDF للمستثمرين.</td></tr>
    </tbody>
  </table>
</div>

<div class="section">
  <h2>13. استخدام النظام للعملات الرقمية (Crypto Trading 24/7 Use Case)</h2>
  <div class="grid2">
    <div class="col2">
      <div class="col2-title">الميزات المدعومة في الكريبتو حالياً</div>
      • <strong>التشغيل على مدار الساعة (24/7):</strong> محول Binance يتعامل مع السوق المستمر دون انقطاع.<br/>
      • <strong>إدارة السيولة والانزلاق:</strong> حساب الفارق السعري وتجنب العملات ذات السيولة الضعيفة.<br/>
      • <strong>فحص التقلب السعري الحاد:</strong> تجميد الدخول عند حدوث طفرات ATR غير طبيعية.
    </div>
    <div class="col2">
      <div class="col2-title">الفروقات بين الوضع الحالي والتوسعات</div>
      • <strong>الموجود اليوم:</strong> تداول على BTC/USDT و ETH/USDT في بيئة Binance Testnet.<br/>
      • <strong>التوسع المطلوب:</strong> دعم تداول أزواج متعددة (Altcoins Basket) والتحوط بالعقود الآجلة.<br/>
      • <strong>مراقبة التكاليف:</strong> مراقبة معدلات التمويل (Funding Rates) في العقود الدائمة.
    </div>
  </div>
</div>
'''

with open('build_master_investment_dossier.html', 'a', encoding='utf-8') as f:
    f.write(html_content)

print("Part 4: Parts 10-13 appended")
