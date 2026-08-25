html_content = '''
<div class="pbreak"></div>

<!-- PAGE 4: PART 5 -->
<div class="section">
  <h2>5. كيف تصنع المنظومة قرار التداول؟ (From Market Data to Trade Execution)</h2>
  
  <div class="diagram-box">
[1. MARKET DATA INGESTION] ──────► [2. DATA VALIDATION & FEATURES] ──────► [3. REGIME DETECTION]
  (WebSocket / REST Feeds)             (Clean OHLCV, RSI, ATR, Volatility)       (Trending / Reverting / Volatile)
                                                                                         │
                                                                                         ▼
[6. TRADE PROPOSAL SCHEMA] ◄────── [5. CONSENSUS & QUORUM >= 70%] ◄─────── [4. AI MULTI-AGENT SWARM]
  (Symbol, Side, Size, StopLoss)       (Dialectic Debate & Agreement)            (Macro, Tech, Sentiment, Valuation)
               │
               ▼
[7. DETERMINISTIC RISK ENGINE] (10 Hard Invariant Rules & Master Kill Switch)
               │
      ┌────────┴────────┐
      ▼ (REJECT)        ▼ (APPROVE)
 [AUDIT DISCARD]   [8. ORDER MANAGEMENT SYSTEM (OMS)]
                            │
               ┌────────────┴────────────┐
               ▼ (DEFAULT)               ▼ (LOCKED)
     [9. PAPER TRADING ENGINE]   [10. LIVE EXECUTION GATE]
       (Fills, Slippage, P&L)      (ENABLE_LIVE == True?)
                                             │
                                             ▼
                                 [11. BROKER EXCHANGES]
                                  (Alpaca / Binance / IBKR)
  </div>

  <h3>مثال تطبيقي عملي لرحلة الصفقة:</h3>
  <div class="card card-success">
    <strong>سيناريو دخول صفقة على أصل مالي (مثل BTC أو SPY):</strong><br/>
    1. <strong>تغذية البيانات:</strong> يرصد النظام حركة سعرية صاعدة مع ارتفاع في الفوليوم وسيولة مستقرة.<br/>
    2. <strong>المؤشرات والبيئة:</strong> مؤشر RSI يسجل 58 (زخم إيجابي غير متضخم)، والـ ATR طبيعي، والبيئة مصنفة كـ <span class="mono">Trending Bullish</span>.<br/>
    3. <strong>مناظرة الوكلاء:</strong> وكيل التحليل الفني يوصي بالشراء، ووكيل الاقتصاد الكلي يؤيد السيولة، ووكيل المشاعر يؤكد الإيجابية بنصاب توافقي 82%.<br/>
    4. <strong>مقترح الصفقة:</strong> يتم توليد كائن <span class="mono">TradeProposal</span> يحدد حجم المركز المقترح (3.5%) ومستوى وقف الخسارة.<br/>
    5. <strong>فحص المخاطر الحتمي:</strong> يفحص محرك المخاطر المحفظة (الخسارة اليومية 0.2% < 2%، الهامش كافٍ، الرمز في القائمة البيضاء) ➔ <strong>APPROVE</strong>.<br/>
    6. <strong>التنفيذ الورقي:</strong> يتم إرسال الأمر للمحاكي واحتساب عمولة 0.05% وانزلاق سعري محاكى وتحديث المحفظة وسجل التدقيق.
  </div>
</div>

<!-- PAGE 5: PART 6 & 7 -->
<div class="section">
  <h2>6. منظومة الذكاء الاصطناعي وحدود العزل (AI Agent Swarm & Strict Isolation)</h2>
  
  <table class="tbl">
    <thead>
      <tr><th>اسم الوكيل (Agent)</th><th>التخصص والمهام</th><th>البيانات التي يراها</th><th>المخرجات والصلاحيات</th></tr>
    </thead>
    <tbody>
      <tr><td><strong>Macro Analyst</strong></td><td>تحليل اتجاه الاقتصاد الكلي والسيولة وأسعار الفائدة.</td><td>عوائد السندات، التضخم، والتقويم الاقتصادي.</td><td>تحديد الاتجاه العام (Bullish/Bearish) دون صلاحية تنفيذ.</td></tr>
      <tr><td><strong>Technical Analyst</strong></td><td>رصد الزخم السعري، الاختراقات، والدعوم والمقاومات.</td><td>شموع OHLCV، RSI، MACD، Bollinger، ATR.</td><td>اقتراح نقطة الدخول ومستوى وقف الخسارة المستهدف.</td></tr>
      <tr><td><strong>Sentiment Analyst</strong></td><td>تحليل مشاعر السوق وتدفق الأخبار ومؤشر الخوف والطمع.</td><td>News Flow، Fear & Greed Index.</td><td>تعديل درجة الثقة (Confidence Score) للاتجاه العام.</td></tr>
      <tr><td><strong>Valuation & Risk Agent</strong></td><td>تقييم نسبة العائد إلى المخاطرة وتحديد حجم المركز الاسترشادي.</td><td>Risk/Reward Ratio، Kelly Formula، المحفظة.</td><td>التوصية بحجم الصفقة كنسبة مئوية استرشادية فقط.</td></tr>
    </tbody>
  </table>

  <h3>الحدود الصارمة بين صلاحيات الذكاء الاصطناعي ومحرك المخاطر:</h3>
  <p>
    • <strong>لا وصول للمفاتيح (Zero Key Access):</strong> مفاتيح الـ API معزولة في طبقة الـ Vault ولا تمر في سياق Prompt نهائياً.<br/>
    • <strong>محرك المخاطر مستقل (Risk Engine Isolation):</strong> محرك المخاطر كود برمجي حتمي لا يخضع لأي استدعاء من الـ LLM.<br/>
    • <strong>حظر التنفيذ المباشر:</strong> لا يملك أي وكيل ذكاء اصطناعي وصولاً إلى كائنات <span class="mono">BrokerAdapter</span> أو تعديل الـ Stop Loss.
  </p>
</div>

<div class="section">
  <h2>7. المحرك الكمي والمؤشرات الرياضية (Quantitative Engine)</h2>
  <table class="tbl">
    <thead>
      <tr><th>المؤشر الكمي (Metric)</th><th>ماذا يقيس رياضياً؟</th><th>لماذا هو حاسم؟</th><th>كيف يؤثر في قرار الصفقة؟</th></tr>
    </thead>
    <tbody>
      <tr><td><strong>RSI (14-period)</strong></td><td>سرعة وقوة التغيرات السعرية من 0 إلى 100.</td><td>تجنب الشراء عند التشبع أو البيع في القاع.</td><td>يمنع الدخول إذا كان RSI > 75 في الشراء.</td></tr>
      <tr><td><strong>ATR (Volatility)</strong></td><td>المدى السعري الحقيقي اليومي للحركة.</td><td>ملاءمة وقف الخسارة مع حركة السوق الحالية.</td><td>يحدد بعد الـ Stop Loss ويقلص حجم المركز عند التقلب العالي.</td></tr>
      <tr><td><strong>Bollinger Bands</strong></td><td>انحرافات معيارية حول المتوسط المتحرك.</td><td>رصد الانضغاط السعري وقرب الانفجار.</td><td>توليد إشارات ارتدادية عند ملامسة الأطراف.</td></tr>
      <tr><td><strong>Kelly Sizing Factor</strong></td><td>حساب الحجم الأمثل للصفقة بناءً على الاحتمالات.</td><td>تعظيم النمو الهندسي للمحفظة بأمان.</td><td>يضبط وزن الصفقة بحد أقصى 5% من رأس المال.</td></tr>
    </tbody>
  </table>
</div>

<div class="pbreak"></div>

<!-- PAGE 6: PART 8 & 9 -->
<div class="section">
  <h2>8. بيئات السوق والتكيف الديناميكي (Market Regime Detection)</h2>
  <p>يقوم محرك تصنيف البيئة بتحديد حالة السوق السائدة وتوجيه استراتيجيات التداول وفقاً للجدول التالي:</p>
  
  <table class="tbl">
    <thead>
      <tr><th>بيئة السوق (Regime)</th><th>الخصائص الفنية والرياضية</th><th>أثر البيئة على الاستراتيجية والدخول</th><th>أثر البيئة على حجم المركز (Sizing)</th></tr>
    </thead>
    <tbody>
      <tr><td><strong>Trending Bullish</strong></td><td>أسعار فوق المتوسطات المتحركة مع فوليوم متصاعد.</td><td>تفعيل استراتيجيات الزخم وشراء الاختراقات.</td><td>الحجم الطبيعي المسموح (Full Size up to 5%).</td></tr>
      <tr><td><strong>Trending Bearish</strong></td><td>أسعار تحت المتوسطات مع قمم هابطة متتالية.</td><td>تفعيل استراتيجيات البيع أو التحوط والتحول للنقد.</td><td>الحجم الطبيعي مع تشديد وقف الخسارة.</td></tr>
      <tr><td><strong>Mean-Reverting (Range)</strong></td><td>تذبذب عرضي محصور بين دعوم ومقاومات وبولينجر.</td><td>تفعيل استراتيجيات الارتداد والبيع والشراء عند الأطراف.</td><td>تقليص الحجم إلى 50% من الحجم المعتاد.</td></tr>
      <tr><td><strong>High Volatility (Spike)</strong></td><td>اتساع حاد في ATR مع شموع متباينة وسيولة غير مستقرة.</td><td>حظر الدخول في صفقات جديدة وتفعيل وضع الحذر.</td><td>تجميد فتح المراكز أو خفض الحجم إلى أدنى حد (1%).</td></tr>
    </tbody>
  </table>
</div>

<div class="section">
  <h2>9. إدارة المخاطر الحتمية وصمامات الأمان (Deterministic Risk Engine)</h2>
  
  <p>يعد محرك المخاطر (<span class="mono">core/risk/deterministic_engine.py</span>) صمام الأمان المؤسسي الأول في المنصة. يفحص كل صفقة ضد <strong>10 صمامات أمان حتمية</strong>:</p>

  <table class="tbl">
    <thead>
      <tr><th>#</th><th>صمام الأمان (Invariant Check)</th><th>معيار الرفض الفوري (Trigger of REJECT)</th><th>أثر الحماية على رأس المال</th></tr>
    </thead>
    <tbody>
      <tr><td>1</td><td>Master Emergency Kill Switch</td><td>تفعيل المفتاح الطارئ من قبل المشغل لأي سبب.</td><td>تجميد فوري لجميع الأوامر ومنع أي صفقة جديدة.</td></tr>
      <tr><td>2</td><td>Daily Loss Limit</td><td>تجاوز الخسارة اليومية للنسبة المحددة (مثلاً 2%).</td><td>حماية الحساب من نزيف الخسائر في الأيام العاصفة.</td></tr>
      <tr><td>3</td><td>Peak-to-Trough Drawdown</td><td>تجاوز سقف التراجع الإجمالي التاريخي (Max Drawdown).</td><td>حظر التداول عند وصول الهبوط لمستوى حرج (مثلاً 10%).</td></tr>
      <tr><td>4</td><td>Gross Leverage Cap</td><td>تجاوز الرافعة المالية الإجمالية للسقف المسموح.</td><td>منع تضخيم المراكز وتعريض المحفظة للتسييل الإجباري.</td></tr>
      <tr><td>5</td><td>Single-Position Sizing Cap</td><td>تجاوز حجم الصفقة الواحدة للنسبة المخصصة (مثلاً 5%).</td><td>منع التركز المفرط في أصل مالي واحد.</td></tr>
      <tr><td>6</td><td>Buying Power & Margin Buffer</td><td>عدم كفاية السيولة النقدية أو الهامش الحر المتاح.</td><td>منع نداء الهامش (Margin Call) والرفض من الوسيط.</td></tr>
      <tr><td>7</td><td>Instrument Whitelist</td><td>طلب تداول أصل غير مدرج في القائمة البيضاء المعتمدة.</td><td>منع التداول العشوائي في أصول غير مختبرة.</td></tr>
      <tr><td>8</td><td>Max Volatility / ATR Filter</td><td>تجاوز التقلب السعري للحد المقبول أثناء الأخبار العنيفة.</td><td>تفادي الانزلاقات السعرية الحادة في فترات الشذوذ.</td></tr>
      <tr><td>9</td><td>Spread & Slippage Tolerance</td><td>اتساع الفارق بين العرض والطلب (Bid-Ask Spread).</td><td>منع تآكل رأس المال في عمولات وفروق أسعار خفية.</td></tr>
      <tr><td>10</td><td>Anti-Churn Rate Limiter</td><td>إرسال أوامر متكررة على نفس الأصل خلال فترة قصيرة.</td><td>منع الإفراط في التداول وحلقات التكرار العشوائية.</td></tr>
    </tbody>
  </table>

  <div class="card card-danger">
    <strong>من يملك السيطرة على المخاطر؟ (Who Controls Risk?):</strong><br/>
    • <strong>محرك المخاطر البرمجي:</strong> يملك الفيتو المطلق (Hard Veto) برفض أي صفقة تخالف المعايير.<br/>
    • <strong>المشغل البشري (Administrator):</strong> يملك صلاحية تفعيل مفتاح الإيقاف الطارئ بنقرة واحدة.<br/>
    • <strong>الذكاء الاصطناعي:</strong> <em>لا يملك أي سلطة لتعديل أو تجاوز حدود المخاطر نهائياً.</em>
  </div>
</div>
'''

with open('build_master_investment_dossier.html', 'a', encoding='utf-8') as f:
    f.write(html_content)

print("Part 3: Parts 5-9 appended")
