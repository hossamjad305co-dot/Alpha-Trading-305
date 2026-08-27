"use client";

import React, { createContext, useContext, useState, useEffect } from "react";

export type Language = "ar" | "en";

export interface Translations {
  // Brand & Header
  brandTitle: string;
  brandSubtitle: string;
  pageHeaderTitle: string;
  pageHeaderSubtitle: string;
  navTitle: string;
  riskLabel: string;
  systemOperational: string;
  securityProtected: string;
  securityWarning: string;
  securityLocked: string;
  securityRecovery: string;
  paperActive: string;
  liveLocked: string;
  liveArmed: string;
  killSwitchArmed: string;
  killSwitchTripped: string;
  aiHealthy: string;
  apiConnected: string;
  apiOffline: string;
  refreshTooltip: string;

  // Operational Domains (Sidebar Sections)
  domainCommand: string;
  domainTrading: string;
  domainInvestment: string;
  domainMarkets: string;
  domainIntelligence: string;
  domainRisk: string;
  domainSecurity: string;
  domainBrokers: string;
  domainSystem: string;

  // Navigation Items
  navOverview: string;
  navLiveStatus: string;
  navTradingEngine: string;
  navTradingVelocity: string;
  navPaperTrading: string;
  navLiveGate: string;
  navInvestmentEngine: string;
  navStrategicPortfolio: string;
  navIncomeDividends: string;
  navTheses: string;
  navAiOperations: string;
  navAiSwarm: string;
  navModelRegistry: string;
  navRoleRouting: string;
  navDecisionExplanations: string;
  navMarketIntelligence: string;
  navRiskControl: string;
  navDrawdownGovernor: string;
  navPortfolioGovernance: string;
  navProfitProtection: string;
  navSecurityCenter: string;
  navAuthentication: string;
  navOtpMfa: string;
  navRecoveryVault: string;
  navSecurityAudit: string;
  navBrokerAccounts: string;
  navCredentialsVault: string;
  navConnectivity: string;
  navNotifications: string;
  navSystemHealth: string;
  navAuditLog: string;
  navPreferences: string;

  // Capital & Sizing Hub
  capitalHubTitle: string;
  capitalHubSubtitle: string;
  activeNavLabel: string;
  maxPositionCapLabel: string;
  dailyLossLockLabel: string;
  perTradeRiskLabel: string;
  suggestedLotsLabel: string;
  kellyAllocationText: string;
  scaleCapitalBtn: string;
  scalingInProgress: string;
  scaleSuccess: string;

  // Safety & Arm Switch
  safetyTitle: string;
  safetySubtitle: string;
  liveExecutionLabel: string;
  liveArmedStatus: string;
  liveLockedStatus: string;
  riskVetoNotice: string;
  masterKillSwitchBtn: string;
  killSwitchSubtext: string;
  killSwitchAlert: string;

  // Broker Gateways
  brokerGatewaysTitle: string;
  brokerGatewaysSubtitle: string;
  slippageLimitLabel: string;
  latencyTimeoutLabel: string;

  // Live Positions Table
  activePositionsTitle: string;
  activePositionsSubtitle: string;
  activePositionsCount: string;
  noPositionsText: string;
  colSymbol: string;
  colMarket: string;
  colSide: string;
  colLots: string;
  colEntryPrice: string;
  colCurrentPrice: string;
  colPnl: string;
  colBreakEven: string;
  colTrailingStop: string;
  colActions: string;
  beLockedBadge: string;
  bePendingBadge: string;
  lock50Btn: string;
  closeBtn: string;

  // Notifications
  notificationsTitle: string;
  notificationsSubtitle: string;
  sendTestAlertBtn: string;
  testAlertSuccess: string;
  telegramLabel: string;
  discordLabel: string;

  // VPS Manager
  vpsManagerTitle: string;
  vpsManagerSubtitle: string;
  mt5Connected: string;
  latencyLabel: string;
  cpuUsageLabel: string;
  ramUsageLabel: string;
  pingNodeBtn: string;
  restartBridgeBtn: string;

  // AI Keys Pool
  aiPoolTitle: string;
  aiPoolSubtitle: string;
  autoRotationLabel: string;
  addNewKeyBtn: string;
  keyAliasCol: string;
  keyProviderCol: string;
  keyMaskedCol: string;
  keyStatusCol: string;
  keyQuotaCol: string;
  keyPriorityCol: string;
  activeStatus: string;
  cooldownStatus: string;

  // Security Center Specifics
  secOverviewTitle: string;
  secOverviewSubtitle: string;
  secActiveModeTitle: string;
  secModeADesc: string;
  secModeBDesc: string;
  secModeCDesc: string;
  secModeDDesc: string;
  secPrimaryPwTitle: string;
  secSecondaryPwTitle: string;
  secOtp1Title: string;
  secOtp2Title: string;
  secRecoveryCodesTitle: string;
  secLockoutTitle: string;
  secLastEventTitle: string;
  secStepUpRequiredTitle: string;
  secAuditTitle: string;
}

const translations: Record<Language, Translations> = {
  ar: {
    // Brand & Header
    brandTitle: "ألفا تريدنج 305",
    brandSubtitle: "مركز تحكم المالك",
    pageHeaderTitle: "ألفا تريدنج 305 — مركز تحكم المالك",
    pageHeaderSubtitle: "العمليات المؤسسية للتداول والاستثمار وإدارة المخاطر والأمان",
    navTitle: "صافي الأصول (NAV):",
    riskLabel: "المخاطرة:",
    systemOperational: "النظام: يعمل بكفاءة",
    securityProtected: "الأمان: محمي بالكامل",
    securityWarning: "الأمان: تحذير",
    securityLocked: "الأمان: مقفل",
    securityRecovery: "الأمان: وضع الاسترداد",
    paperActive: "تجريبي: نشط (بدون أموال حقيقية)",
    liveLocked: "التداول الحي: مقفل بأمان",
    liveArmed: "التداول الحي: مسلّح",
    killSwitchArmed: "قاطع الطوارئ: مسلّح",
    killSwitchTripped: "قاطع الطوارئ: تم التفعيل",
    aiHealthy: "الذكاء الاصطناعي: تداول كمي مجاني ($0.00)",
    apiConnected: "الـ API: متصل",
    apiOffline: "الـ API: غير متصل (نمط الحماية المحلي)",
    refreshTooltip: "تحديث جميع البيانات اللحظية",

    // Operational Domains (Sidebar Sections)
    domainCommand: "القيادة المركزية",
    domainTrading: "محركات التداول",
    domainInvestment: "الاستثمار والمحافظ",
    domainMarkets: "الأسواق الـ 12",
    domainIntelligence: "الذكاء والاستخبارات",
    domainRisk: "إدارة المخاطر والحوكمة",
    domainSecurity: "مركز الأمان والمصادقة",
    domainBrokers: "الوسطاء وبوابات الربط",
    domainSystem: "النظام والتفضيلات",

    // Navigation Items
    navOverview: "نظرة عامة وقمرة العمليات",
    navLiveStatus: "حالة النظام المباشرة",
    navTradingEngine: "محرك التداول اللحظي",
    navTradingVelocity: "سرعة وديناميكية التداول",
    navPaperTrading: "التداول التجريبي والمختبر",
    navLiveGate: "بوابة وتراخيص التداول الحي",
    navInvestmentEngine: "محرك الاستثمار الاستراتيجي",
    navStrategicPortfolio: "تخصيص رأس المال والمحفظة",
    navIncomeDividends: "محفظة الدخل والعوائد",
    navTheses: "أطروحات وفرص النمو",
    navAiOperations: "عمليات الذكاء الاصطناعي",
    navAiSwarm: "سرب عملاء الـ AI (166+)",
    navModelRegistry: "سجل وتوجيه النماذج",
    navRoleRouting: "توزيع أدوار النماذج (L0-L3)",
    navDecisionExplanations: "تفسيرات قرارات التداول",
    navMarketIntelligence: "استخبارات السوق والأخبار",
    navRiskControl: "غرفة التحكم في المخاطر",
    navDrawdownGovernor: "حاكم التراجع والحد اليومي",
    navPortfolioGovernance: "حوكمة توازن المحافظ",
    navProfitProtection: "حماية وتأمين الأرباح",
    navSecurityCenter: "لوحة الأمان المؤسسي الشاملة",
    navAuthentication: "كلمات المرور الرئيسية والثانوية",
    navOtpMfa: "مركز التحقق متعدد القنوات (MFA)",
    navRecoveryVault: "خزينة أكواد الطوارئ",
    navSecurityAudit: "سجل التدقيق الأمني المشفر",
    navBrokerAccounts: "حسابات الوسطاء ECN/STP",
    navCredentialsVault: "خزينة المفاتيح والبيانات المشفرة",
    navConnectivity: "حالة الاتصال وزمن الاستجابة",
    navNotifications: "التنبيهات وقنوات الإشعار",
    navSystemHealth: "صحة السيرفرات والبنية التحتية",
    navAuditLog: "سجل التدقيق الشامل للنظام",
    navPreferences: "تفضيلات الواجهة واللغة",

    // Capital & Sizing Hub
    capitalHubTitle: "لوحة إدارة وتوسيع رأس المال (Capital & Sizing Hub)",
    capitalHubSubtitle: "تحجيم ديناميكي وفق معادلة Fractional Kelly وحساب اللوت الدقيق",
    activeNavLabel: "قيمة رأس المال النشط للمحفظة (Active Account NAV):",
    maxPositionCapLabel: "أقصى حجم مركز (10%)",
    dailyLossLockLabel: "قفل الخسارة اليومي (1.5%)",
    perTradeRiskLabel: "ميزانية الصفقة (0.5%)",
    suggestedLotsLabel: "عقود اللوت المقترحة",
    kellyAllocationText: "تخصيص ربع كيلي (Quarter-Kelly):",
    scaleCapitalBtn: "تطبيق وتحديث المحفظة (Scale Capital)",
    scalingInProgress: "جاري تطبيق وتحديث رأس المال...",
    scaleSuccess: "تم تطبيق وتحديث حجم رأس المال بنجاح!",

    // Safety & Arm Switch
    safetyTitle: "أزرار الأمان والتحكم الحي (Safety & Switch)",
    safetySubtitle: "مفتاح التسليح للتداول الحقيقي وزر الإيقاف الطارئ الشامل",
    liveExecutionLabel: "التداول الحقيقي (Live Execution)",
    liveArmedStatus: "مسلّح — متصل بالوسطاء",
    liveLockedStatus: "مقفل — تداول تجريبي فقط",
    riskVetoNotice: "سلطة الفيتو لمحرك المخاطر: نشطة (إذا رُفضت الصفقة 0 اتصالات بالوسيط).",
    masterKillSwitchBtn: "زر الإيقاف الطارئ (MASTER KILL-SWITCH)",
    killSwitchSubtext: "يغلق فوراً كافة الصفقات النشطة ويلغي الأوامر المعلقة ويفرغ دفتر الأوامر",
    killSwitchAlert: "تم تفعيل الإيقاف الطارئ: تم إغلاق جميع الصفقات وتجميد محرك المخاطر.",

    // Broker Gateways
    brokerGatewaysTitle: "حالة بوابات التنفيذ والوسطاء (Broker Gateways Status)",
    brokerGatewaysSubtitle: "محولات ECN الحية مع مراقبة الانزلاق وزمن الاستجابة",
    slippageLimitLabel: "حد الانزلاق:",
    latencyTimeoutLabel: "مهلة الاستجابة:",

    // Live Positions Table
    activePositionsTitle: "جدول الصفقات النشطة (Live Active Positions)",
    activePositionsSubtitle: "متابعة لحظية للوقف المتحرك وتأمين الدخول وجني الأرباح الجزئي",
    activePositionsCount: "الصفقات النشطة:",
    noPositionsText: "لا توجد صفقات نشطة حالياً في دفتر الأوامر.",
    colSymbol: "الأداة المالية",
    colMarket: "السوق",
    colSide: "النوع",
    colLots: "حجم اللوت",
    colEntryPrice: "سعر الدخول",
    colCurrentPrice: "السعر الحالي",
    colPnl: "الربح (PnL)",
    colBreakEven: "تأمين الدخول",
    colTrailingStop: "الوقف المتحرك (ATR)",
    colActions: "إجراءات",
    beLockedBadge: "مؤمّن (BE)",
    bePendingBadge: "في انتظار +1.0R",
    lock50Btn: "تأمين 50%",
    closeBtn: "إغلاق",

    // Notifications
    notificationsTitle: "إعدادات التنبيهات الفورية (Notifications Config)",
    notificationsSubtitle: "مرسل التنبيهات المؤسسي عبر بوت تليجرام وويب هوك ديسكورد",
    sendTestAlertBtn: "إرسال تنبيه تجريبي (Send Test Alert)",
    testAlertSuccess: "تم إرسال التنبيه التجريبي بنجاح عبر Telegram و Discord [200 OK].",
    telegramLabel: "معرف بوت وتليجرام والـ Chat ID",
    discordLabel: "رابط Discord Webhook URL",

    // VPS Manager
    vpsManagerTitle: "إدارة خوادم الـ VPS ومنصة MT5 (VPS Execution Nodes)",
    vpsManagerSubtitle: "بث حي لحالة اتصال MT5 وتحديث لحظي كل 500ms عبر Supabase",
    mt5Connected: "متصل بـ MT5",
    latencyLabel: "سرعة الاستجابة",
    cpuUsageLabel: "استهلاك المعالج",
    ramUsageLabel: "استهلاك الذاكرة",
    pingNodeBtn: "فحص الاتصال",
    restartBridgeBtn: "إعادة تشغيل الجسر",

    // AI Keys Pool
    aiPoolTitle: "مجمع حسابات ومفاتيح الذكاء الاصطناعي (Multi-AI Account Pool)",
    aiPoolSubtitle: "تدوير تلقائي للتوكنات لتفادي حدود الاستخدام في الحسابات المجانية",
    autoRotationLabel: "التدوير التلقائي:",
    addNewKeyBtn: "إضافة حساب ذكاء اصطناعي",
    keyAliasCol: "اسم الحساب (Alias)",
    keyProviderCol: "المزود (Provider)",
    keyMaskedCol: "المفتاح المشفر",
    keyStatusCol: "الحالة",
    keyQuotaCol: "الاستهلاك اليومي (Quota)",
    keyPriorityCol: "الأولوية",
    activeStatus: "نشط",
    cooldownStatus: "تبريد مؤقت",

    // Security Center Specifics
    secOverviewTitle: "لوحة الأمان المؤسسي الشاملة (Security Center Overview)",
    secOverviewSubtitle: "حماية سيادية متعددة الطبقات مع مصادقة مشددة وخزينة مشفرة",
    secActiveModeTitle: "مستوى الأمان النشط:",
    secModeADesc: "الوصول اليومي القياسي (كلمة مرور واحدة + رمز OTP واحد)",
    secModeBDesc: "حماية إدارية معززة (كلمتا مرور + رمز OTP واحد)",
    secModeCDesc: "حماية مزدوجة القنوات (كلمة مرور واحدة + رمزا OTP بقناتين منفصلتين)",
    secModeDDesc: "أعلى مستوى أمان سيادي (كلمتا مرور + رمزا OTP بقناتين منفصلتين)",
    secPrimaryPwTitle: "كلمة المرور الرئيسية (Primary Password)",
    secSecondaryPwTitle: "كلمة المرور الثانوية المستقلة (Secondary Password)",
    secOtp1Title: "قناة التحقق الأولى (OTP 1)",
    secOtp2Title: "قناة التحقق الثانية (OTP 2)",
    secRecoveryCodesTitle: "أكواد الاسترداد الاحتياطية",
    secLockoutTitle: "حالة الحظر الأمني",
    secLastEventTitle: "آخر حدث أمني مسجل",
    secStepUpRequiredTitle: "المصادقة المشددة مطلوبة (Step-Up Authentication)",
    secAuditTitle: "سجل التدقيق الأمني المشفر (Immutable Security Audit Ledger)",
  },
  en: {
    // Brand & Header
    brandTitle: "ALPHA TRADING 305",
    brandSubtitle: "OWNER CONTROL CENTER",
    pageHeaderTitle: "ALPHA TRADING 305 — OWNER CONTROL CENTER",
    pageHeaderSubtitle: "Institutional Trading, Investment, Risk & Security Operations",
    navTitle: "NAV:",
    riskLabel: "Risk:",
    systemOperational: "SYSTEM: OPERATIONAL",
    securityProtected: "SECURITY: PROTECTED",
    securityWarning: "SECURITY: WARNING",
    securityLocked: "SECURITY: LOCKED",
    securityRecovery: "SECURITY: RECOVERY MODE",
    paperActive: "PAPER: ACTIVE — NO REAL MONEY",
    liveLocked: "LIVE: HARD LOCKED",
    liveArmed: "LIVE: ARMED",
    killSwitchArmed: "KILL SWITCH: ARMED",
    killSwitchTripped: "KILL SWITCH: TRIPPED",
    aiHealthy: "AI: HEALTHY ($0.00 ZERO-COST QUANT)",
    apiConnected: "API: CONNECTED",
    apiOffline: "API: OFFLINE (LOCAL QUANT SAFETY MODE)",
    refreshTooltip: "Refresh All Telemetry",

    // Operational Domains (Sidebar Sections)
    domainCommand: "COMMAND",
    domainTrading: "TRADING",
    domainInvestment: "INVESTMENT",
    domainMarkets: "MARKETS",
    domainIntelligence: "INTELLIGENCE",
    domainRisk: "RISK",
    domainSecurity: "SECURITY",
    domainBrokers: "BROKERS",
    domainSystem: "SYSTEM",

    // Navigation Items
    navOverview: "Overview & Cockpit",
    navLiveStatus: "Live System Status",
    navTradingEngine: "Trading Engine",
    navTradingVelocity: "Trading Velocity",
    navPaperTrading: "Paper Trading & Lab",
    navLiveGate: "Live Trading Gate",
    navInvestmentEngine: "Investment Engine",
    navStrategicPortfolio: "Strategic Portfolio & Capital",
    navIncomeDividends: "Income & Dividends",
    navTheses: "Investment Theses",
    navAiOperations: "AI Operations",
    navAiSwarm: "AI Swarm (166+ Agents)",
    navModelRegistry: "Model Registry & Routing",
    navRoleRouting: "Role Routing (L0-L3)",
    navDecisionExplanations: "Decision Explanations",
    navMarketIntelligence: "Market Intelligence & News",
    navRiskControl: "Risk Control Room",
    navDrawdownGovernor: "Drawdown Governor",
    navPortfolioGovernance: "Portfolio Governance",
    navProfitProtection: "Profit Protection",
    navSecurityCenter: "Security Center",
    navAuthentication: "Authentication & Passwords",
    navOtpMfa: "OTP & MFA Center",
    navRecoveryVault: "Emergency Recovery Vault",
    navSecurityAudit: "Security Audit Ledger",
    navBrokerAccounts: "Broker Accounts",
    navCredentialsVault: "Credentials & Secrets Vault",
    navConnectivity: "Broker Connectivity & Latency",
    navNotifications: "Notifications & Alerts",
    navSystemHealth: "System Health & VPS",
    navAuditLog: "System Audit Log",
    navPreferences: "Preferences & Language",

    // Capital & Sizing Hub
    capitalHubTitle: "Capital & Sizing Hub",
    capitalHubSubtitle: "Dynamic Fractional Kelly sizing & precision lot calculation",
    activeNavLabel: "Active Account NAV:",
    maxPositionCapLabel: "Max Position Cap (10%)",
    dailyLossLockLabel: "Daily Loss Lock (1.5%)",
    perTradeRiskLabel: "Per-Trade Risk Budget (0.5%)",
    suggestedLotsLabel: "Suggested Lot Sizing",
    kellyAllocationText: "Quarter-Kelly Allocation:",
    scaleCapitalBtn: "Apply & Scale Capital",
    scalingInProgress: "Applying capital scaling...",
    scaleSuccess: "Capital sizing updated successfully!",

    // Safety & Arm Switch
    safetyTitle: "Safety & Live Switch",
    safetySubtitle: "Live execution arming switch and global kill switch",
    liveExecutionLabel: "Live Execution",
    liveArmedStatus: "ARMED — Connected to Brokers",
    liveLockedStatus: "LOCKED — Paper Simulation Only",
    riskVetoNotice: "Risk Governor Veto: ACTIVE (0 broker calls on risk rejection).",
    masterKillSwitchBtn: "MASTER KILL-SWITCH",
    killSwitchSubtext: "Immediately flattens all active positions and purges order book",
    killSwitchAlert: "EMERGENCY HALT TRIGGERED: Positions flattened & risk frozen.",

    // Broker Gateways
    brokerGatewaysTitle: "Broker Gateways Status",
    brokerGatewaysSubtitle: "Live ECN adapters with real-time slippage & latency monitoring",
    slippageLimitLabel: "Slippage Cap:",
    latencyTimeoutLabel: "Timeout Cap:",

    // Live Positions Table
    activePositionsTitle: "Live Active Positions",
    activePositionsSubtitle: "Real-time ATR trailing stop & break-even management",
    activePositionsCount: "Active Positions:",
    noPositionsText: "No open positions currently in the order book.",
    colSymbol: "Instrument",
    colMarket: "Market",
    colSide: "Side",
    colLots: "Lots",
    colEntryPrice: "Entry Price",
    colCurrentPrice: "Current Price",
    colPnl: "P&L",
    colBreakEven: "Break-Even",
    colTrailingStop: "Trailing Stop (ATR)",
    colActions: "Actions",
    beLockedBadge: "LOCKED (BE)",
    bePendingBadge: "Awaiting +1.0R",
    lock50Btn: "Lock 50%",
    closeBtn: "Close",

    // Notifications
    notificationsTitle: "Notifications Configuration",
    notificationsSubtitle: "Institutional Telegram bot & Discord webhook dispatcher",
    sendTestAlertBtn: "Send Test Alert",
    testAlertSuccess: "Test alert dispatched successfully to Telegram & Discord [200 OK].",
    telegramLabel: "Telegram Bot Token & Chat ID",
    discordLabel: "Discord Webhook URL",

    // VPS Manager
    vpsManagerTitle: "VPS Execution Nodes & MT5 Bridge",
    vpsManagerSubtitle: "Live MT5 bridge heartbeat updated every 500ms via Supabase",
    mt5Connected: "MT5 Connected",
    latencyLabel: "Latency",
    cpuUsageLabel: "CPU Usage",
    ramUsageLabel: "RAM Usage",
    pingNodeBtn: "Ping Node",
    restartBridgeBtn: "Restart Bridge",

    // AI Keys Pool
    aiPoolTitle: "Multi-AI Account Pool & Token Rotator",
    aiPoolSubtitle: "Automatic token rotation to prevent tier exhaustion",
    autoRotationLabel: "Auto-Rotation:",
    addNewKeyBtn: "Add AI Provider Key",
    keyAliasCol: "Account Alias",
    keyProviderCol: "Provider",
    keyMaskedCol: "Encrypted Key",
    keyStatusCol: "Status",
    keyQuotaCol: "Daily Quota",
    keyPriorityCol: "Priority",
    activeStatus: "ACTIVE",
    cooldownStatus: "COOLDOWN",

    // Security Center Specifics
    secOverviewTitle: "Security Center Overview",
    secOverviewSubtitle: "Multi-layer sovereign protection with step-up MFA and encrypted vault",
    secActiveModeTitle: "Active Security Mode:",
    secModeADesc: "Standard daily access (1 Password + 1 OTP)",
    secModeBDesc: "Enhanced administrative protection (2 Passwords + 1 OTP)",
    secModeCDesc: "Dual-channel MFA protection (1 Password + 2 OTPs via independent channels)",
    secModeDDesc: "Maximum sovereign security (2 Passwords + 2 OTPs via independent channels)",
    secPrimaryPwTitle: "Primary Password",
    secSecondaryPwTitle: "Secondary Independent Password",
    secOtp1Title: "Primary OTP Channel",
    secOtp2Title: "Secondary OTP Channel",
    secRecoveryCodesTitle: "Emergency Recovery Codes",
    secLockoutTitle: "Security Lockout Status",
    secLastEventTitle: "Last Security Event",
    secStepUpRequiredTitle: "Step-Up Authentication Required",
    secAuditTitle: "Immutable Security Audit Ledger",
  },
};

interface LanguageContextType {
  language: Language;
  setLanguage: (lang: Language) => void;
  t: Translations;
  isRtl: boolean;
}

const LanguageContext = createContext<LanguageContextType>({
  language: "ar",
  setLanguage: () => {},
  t: translations.ar,
  isRtl: true,
});

export function LanguageProvider({ children }: { children: React.ReactNode }) {
  const [language, setLanguageState] = useState<Language>("ar");

  useEffect(() => {
    const saved = localStorage.getItem("alpha_lang") as Language | null;
    if (saved === "ar" || saved === "en") {
      setLanguageState(saved);
      document.documentElement.lang = saved;
      document.documentElement.dir = saved === "ar" ? "rtl" : "ltr";
    } else {
      document.documentElement.lang = "ar";
      document.documentElement.dir = "rtl";
    }
  }, []);

  const setLanguage = (lang: Language) => {
    setLanguageState(lang);
    localStorage.setItem("alpha_lang", lang);
    document.documentElement.lang = lang;
    document.documentElement.dir = lang === "ar" ? "rtl" : "ltr";
  };

  const value = {
    language,
    setLanguage,
    t: translations[language],
    isRtl: language === "ar",
  };

  return <LanguageContext.Provider value={value}>{children}</LanguageContext.Provider>;
}

export function useI18n() {
  return useContext(LanguageContext);
}

export function useLanguage() {
  const ctx = useContext(LanguageContext);
  return {
    lang: ctx.language,
    setLang: ctx.setLanguage,
    t: ctx.t,
    isRtl: ctx.isRtl,
  };
}

