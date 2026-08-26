"""Alpha Trading 305 - Institutional Market Calendar & Scheduling Engine.

Provides authoritative session schedules, holiday calendars, rollover windows,
and trading eligibility for all 12 independent market engines:
1. FOREX (24/5 - Sun 22:00 UTC to Fri 22:00 UTC, daily rollover)
2. CRYPTO (24/7/365 continuous)
3. EQUITIES (US NYSE/NASDAQ 09:30 - 16:00 EST / 14:30 - 21:00 UTC)
4. ETF (US Exchange hours)
5. COMMODITIES (CME/NYMEX Globex 18:00 Sun - 17:00 Fri EST with 1h daily break)
6. INDICES (CME Equity Futures / Cash session)
7. FUTURES (CME/ICE session rules)
8. OPTIONS (US Equity/Index Options 09:30 - 16:00/16:15 EST)
9. BONDS (Fixed Income SIFMA hours 08:00 - 17:00 EST)
10. REITS (US Real Estate Investment Trusts 09:30 - 16:00 EST)
11. CARBON_MARKETS (ICE/EEX European Carbon EUAs 07:00 - 17:00 UTC)
12. INTEREST_RATES (SOFR/Euribor Futures 07:00 - 17:00 EST)
"""

from datetime import datetime, time as dtime, timezone, timedelta
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple
from pydantic import BaseModel


class MarketState(str, Enum):
    OPEN = "OPEN"
    CLOSED = "CLOSED"
    PRE_MARKET = "PRE_MARKET"
    AFTER_HOURS = "AFTER_HOURS"
    ROLLOVER_BREAK = "ROLLOVER_BREAK"
    MAINTENANCE = "MAINTENANCE"
    HOLIDAY = "HOLIDAY"
    WEEKEND = "WEEKEND"


class MarketSessionInfo(BaseModel):
    market_id: str
    market_name: str
    state: MarketState
    is_trading_eligible: bool
    current_session: str
    time_utc: str
    next_open_utc: str
    next_close_utc: str
    is_holiday: bool
    holiday_name: Optional[str] = None
    data_age_seconds: float = 0.0
    liquidity_rating: str = "NORMAL"  # HIGH, NORMAL, LOW, ILLIQUID
    spread_status: str = "NORMAL"  # TIGHT, NORMAL, WIDE, ABNORMAL
    notes: str = ""


class MarketCalendarEngine:
    """Authoritative calendar and session state manager for all 12 market engines."""

    US_HOLIDAYS_2026 = {
        "2026-01-01": "New Year's Day",
        "2026-01-19": "Martin Luther King Jr. Day",
        "2026-02-16": "Presidents' Day",
        "2026-04-03": "Good Friday",
        "2026-05-25": "Memorial Day",
        "2026-06-19": "Juneteenth",
        "2026-07-03": "Independence Day (Observed)",
        "2026-09-07": "Labor Day",
        "2026-11-26": "Thanksgiving Day",
        "2026-12-25": "Christmas Day",
    }

    EU_HOLIDAYS_2026 = {
        "2026-01-01": "New Year's Day",
        "2026-04-03": "Good Friday",
        "2026-04-06": "Easter Monday",
        "2026-05-01": "Labour Day",
        "2026-12-25": "Christmas Day",
        "2026-12-26": "Boxing Day",
    }

    @classmethod
    def get_market_session(cls, market_id: str, dt_utc: Optional[datetime] = None) -> MarketSessionInfo:
        """Inspect the current session state and trading eligibility for a target market."""
        now = dt_utc or datetime.now(timezone.utc)
        weekday = now.weekday()  # 0=Mon, 6=Sun
        date_str = now.strftime("%Y-%m-%d")
        time_utc = now.time()

        m_id = market_id.upper().strip()

        # ---------------------------------------------------------
        # 1. CRYPTO: 24/7/365 continuous scanning
        # ---------------------------------------------------------
        if m_id == "CRYPTO":
            return MarketSessionInfo(
                market_id="CRYPTO",
                market_name="Crypto Continuous Engine",
                state=MarketState.OPEN,
                is_trading_eligible=True,
                current_session="24/7 Global Decentralized",
                time_utc=now.isoformat(),
                next_open_utc=now.isoformat(),
                next_close_utc=(now + timedelta(days=365)).isoformat(),
                is_holiday=False,
                liquidity_rating="HIGH",
                spread_status="NORMAL",
                notes="Continuous 24/7 spot and perpetual orderbook feeds.",
            )

        # ---------------------------------------------------------
        # 2. FOREX: Sun 22:00 UTC to Fri 22:00 UTC
        # ---------------------------------------------------------
        if m_id == "FOREX":
            is_holiday = date_str in ["2026-01-01", "2026-12-25"]
            if is_holiday:
                return MarketSessionInfo(
                    market_id="FOREX",
                    market_name="Forex Engine",
                    state=MarketState.HOLIDAY,
                    is_trading_eligible=False,
                    current_session="Global Bank Holiday",
                    time_utc=now.isoformat(),
                    next_open_utc=(now + timedelta(days=1)).replace(hour=22, minute=0, second=0).isoformat(),
                    next_close_utc=(now + timedelta(days=1)).isoformat(),
                    is_holiday=True,
                    holiday_name="Global FX Holiday",
                    notes="Interbank settlements closed on Christmas / New Year.",
                )

            # Weekend: Fri 22:00 UTC to Sun 22:00 UTC
            if (weekday == 4 and time_utc >= dtime(22, 0)) or (weekday == 5) or (weekday == 6 and time_utc < dtime(22, 0)):
                # Calculate Sunday 22:00 UTC open
                days_to_sun = (6 - weekday) % 7 if weekday != 6 else 0
                next_open = (now + timedelta(days=days_to_sun)).replace(hour=22, minute=0, second=0, microsecond=0)
                return MarketSessionInfo(
                    market_id="FOREX",
                    market_name="Forex Engine",
                    state=MarketState.WEEKEND,
                    is_trading_eligible=False,
                    current_session="Weekend Closure",
                    time_utc=now.isoformat(),
                    next_open_utc=next_open.isoformat(),
                    next_close_utc=(next_open + timedelta(days=5)).isoformat(),
                    is_holiday=False,
                    liquidity_rating="ILLIQUID",
                    spread_status="WIDE",
                    notes="Forex market closed over weekend.",
                )

            # Daily rollover gap: 21:55 UTC to 22:05 UTC (NY 5:00 PM EST)
            if dtime(21, 55) <= time_utc <= dtime(22, 5):
                return MarketSessionInfo(
                    market_id="FOREX",
                    market_name="Forex Engine",
                    state=MarketState.ROLLOVER_BREAK,
                    is_trading_eligible=False,
                    current_session="NY Rollover Window",
                    time_utc=now.isoformat(),
                    next_open_utc=now.replace(minute=5, second=0, microsecond=0).isoformat(),
                    next_close_utc=(now + timedelta(days=1)).replace(hour=21, minute=55).isoformat(),
                    is_holiday=False,
                    liquidity_rating="LOW",
                    spread_status="WIDE",
                    notes="Daily NY rollover swap spread widening.",
                )

            # Active FX Sessions
            active_session = "London / NY Overlap" if dtime(13, 0) <= time_utc <= dtime(17, 0) else (
                "New York Session" if dtime(13, 0) <= time_utc <= dtime(21, 55) else (
                    "London Session" if dtime(8, 0) <= time_utc < dtime(13, 0) else (
                        "Tokyo / Asian Session" if (dtime(0, 0) <= time_utc < dtime(8, 0) or time_utc >= dtime(22, 0)) else "Sydney Session"
                    )
                )
            )

            return MarketSessionInfo(
                market_id="FOREX",
                market_name="Forex Engine",
                state=MarketState.OPEN,
                is_trading_eligible=True,
                current_session=active_session,
                time_utc=now.isoformat(),
                next_open_utc=now.isoformat(),
                next_close_utc=(now + timedelta(days=(4 - weekday) if weekday <= 4 else 0)).replace(hour=22, minute=0, second=0).isoformat(),
                is_holiday=False,
                liquidity_rating="HIGH" if "Overlap" in active_session else "NORMAL",
                spread_status="TIGHT",
                notes="Interbank spot FX trading active.",
            )

        # ---------------------------------------------------------
        # 3. US EQUITY-LIKE MARKETS (Equities, ETF, REITs, Options)
        # Regular: 14:30 UTC - 21:00 UTC (09:30 - 16:00 EST), Mon-Fri
        # ---------------------------------------------------------
        if m_id in ["EQUITIES", "ETF", "REITS", "OPTIONS"]:
            name_map = {
                "EQUITIES": "Equities Engine",
                "ETF": "ETF Engine",
                "REITS": "REITs Engine",
                "OPTIONS": "Options Engine",
            }
            market_name = name_map.get(m_id, m_id)

            if date_str in cls.US_HOLIDAYS_2026:
                h_name = cls.US_HOLIDAYS_2026[date_str]
                return MarketSessionInfo(
                    market_id=m_id,
                    market_name=market_name,
                    state=MarketState.HOLIDAY,
                    is_trading_eligible=False,
                    current_session=f"Holiday: {h_name}",
                    time_utc=now.isoformat(),
                    next_open_utc=(now + timedelta(days=1)).replace(hour=14, minute=30, second=0).isoformat(),
                    next_close_utc=(now + timedelta(days=1)).replace(hour=21, minute=0, second=0).isoformat(),
                    is_holiday=True,
                    holiday_name=h_name,
                    notes=f"US exchanges closed for {h_name}.",
                )

            if weekday in [5, 6]:  # Saturday or Sunday
                days_to_mon = (7 - weekday)
                next_open = (now + timedelta(days=days_to_mon)).replace(hour=14, minute=30, second=0, microsecond=0)
                return MarketSessionInfo(
                    market_id=m_id,
                    market_name=market_name,
                    state=MarketState.WEEKEND,
                    is_trading_eligible=False,
                    current_session="Weekend Closure",
                    time_utc=now.isoformat(),
                    next_open_utc=next_open.isoformat(),
                    next_close_utc=(next_open + timedelta(hours=6, minutes=30)).isoformat(),
                    is_holiday=False,
                    liquidity_rating="ILLIQUID",
                    spread_status="WIDE",
                    notes="US cash markets closed on weekends.",
                )

            # Weekday Sessions
            if dtime(14, 30) <= time_utc <= dtime(21, 0):
                return MarketSessionInfo(
                    market_id=m_id,
                    market_name=market_name,
                    state=MarketState.OPEN,
                    is_trading_eligible=True,
                    current_session="Regular Trading Hours (NYSE/NASDAQ)",
                    time_utc=now.isoformat(),
                    next_open_utc=now.isoformat(),
                    next_close_utc=now.replace(hour=21, minute=0, second=0, microsecond=0).isoformat(),
                    is_holiday=False,
                    liquidity_rating="HIGH",
                    spread_status="TIGHT",
                    notes="Cash market open for continuous paper execution.",
                )
            elif dtime(9, 0) <= time_utc < dtime(14, 30):
                return MarketSessionInfo(
                    market_id=m_id,
                    market_name=market_name,
                    state=MarketState.PRE_MARKET,
                    is_trading_eligible=False,
                    current_session="Pre-Market Session (04:00 - 09:30 EST)",
                    time_utc=now.isoformat(),
                    next_open_utc=now.replace(hour=14, minute=30, second=0, microsecond=0).isoformat(),
                    next_close_utc=now.replace(hour=21, minute=0, second=0, microsecond=0).isoformat(),
                    is_holiday=False,
                    liquidity_rating="LOW",
                    spread_status="WIDE",
                    notes="Pre-market quoting; new executions restricted to regular hours.",
                )
            else:
                next_open = (now + timedelta(days=1)).replace(hour=14, minute=30, second=0, microsecond=0) if time_utc > dtime(21, 0) else now.replace(hour=14, minute=30, second=0, microsecond=0)
                return MarketSessionInfo(
                    market_id=m_id,
                    market_name=market_name,
                    state=MarketState.CLOSED,
                    is_trading_eligible=False,
                    current_session="Overnight Closed",
                    time_utc=now.isoformat(),
                    next_open_utc=next_open.isoformat(),
                    next_close_utc=(next_open + timedelta(hours=6, minutes=30)).isoformat(),
                    is_holiday=False,
                    liquidity_rating="ILLIQUID",
                    spread_status="WIDE",
                    notes="Market closed until next regular session open.",
                )

        # ---------------------------------------------------------
        # 4. COMMODITIES, FUTURES, INDICES (CME Globex Schedule)
        # 23 hours/day (Sun 18:00 EST - Fri 17:00 EST, 1h daily break)
        # ---------------------------------------------------------
        if m_id in ["COMMODITIES", "FUTURES", "INDICES"]:
            name_map = {
                "COMMODITIES": "Commodities Engine",
                "FUTURES": "Futures Engine",
                "INDICES": "Indices Engine",
            }
            market_name = name_map.get(m_id, m_id)

            if weekday == 5 or (weekday == 4 and time_utc >= dtime(22, 0)) or (weekday == 6 and time_utc < dtime(23, 0)):
                days_to_sun = (6 - weekday) % 7 if weekday != 6 else 0
                next_open = (now + timedelta(days=days_to_sun)).replace(hour=23, minute=0, second=0, microsecond=0)
                return MarketSessionInfo(
                    market_id=m_id,
                    market_name=market_name,
                    state=MarketState.WEEKEND,
                    is_trading_eligible=False,
                    current_session="CME Globex Weekend Halt",
                    time_utc=now.isoformat(),
                    next_open_utc=next_open.isoformat(),
                    next_close_utc=(next_open + timedelta(days=5)).isoformat(),
                    is_holiday=False,
                    liquidity_rating="ILLIQUID",
                    spread_status="WIDE",
                    notes="CME Globex closed for weekend.",
                )

            # Daily maintenance break (22:00 - 23:00 UTC)
            if dtime(22, 0) <= time_utc <= dtime(23, 0):
                return MarketSessionInfo(
                    market_id=m_id,
                    market_name=market_name,
                    state=MarketState.MAINTENANCE,
                    is_trading_eligible=False,
                    current_session="CME Daily Maintenance Halt",
                    time_utc=now.isoformat(),
                    next_open_utc=now.replace(hour=23, minute=0, second=0, microsecond=0).isoformat(),
                    next_close_utc=(now + timedelta(days=1)).replace(hour=22, minute=0, second=0).isoformat(),
                    is_holiday=False,
                    liquidity_rating="LOW",
                    spread_status="WIDE",
                    notes="Daily 60-minute settlement and clearing pause.",
                )

            return MarketSessionInfo(
                market_id=m_id,
                market_name=market_name,
                state=MarketState.OPEN,
                is_trading_eligible=True,
                current_session="CME Globex Electronic Trading",
                time_utc=now.isoformat(),
                next_open_utc=now.isoformat(),
                next_close_utc=(now + timedelta(days=(4 - weekday) if weekday <= 4 else 0)).replace(hour=22, minute=0, second=0).isoformat(),
                is_holiday=False,
                liquidity_rating="HIGH",
                spread_status="TIGHT",
                notes="Active futures and commodity derivatives trading.",
            )

        # ---------------------------------------------------------
        # 5. FIXED INCOME, INTEREST RATES (SIFMA Bond Market)
        # 13:00 - 22:00 UTC (08:00 - 17:00 EST), Mon-Fri
        # ---------------------------------------------------------
        if m_id in ["BONDS", "INTEREST_RATES"]:
            name_map = {
                "BONDS": "Fixed Income Engine",
                "INTEREST_RATES": "Interest Rates Engine",
            }
            market_name = name_map.get(m_id, m_id)

            if date_str in cls.US_HOLIDAYS_2026:
                h_name = cls.US_HOLIDAYS_2026[date_str]
                return MarketSessionInfo(
                    market_id=m_id,
                    market_name=market_name,
                    state=MarketState.HOLIDAY,
                    is_trading_eligible=False,
                    current_session=f"SIFMA Holiday: {h_name}",
                    time_utc=now.isoformat(),
                    next_open_utc=(now + timedelta(days=1)).replace(hour=13, minute=0, second=0).isoformat(),
                    next_close_utc=(now + timedelta(days=1)).replace(hour=22, minute=0, second=0).isoformat(),
                    is_holiday=True,
                    holiday_name=h_name,
                    notes=f"SIFMA US Bond Market closed for {h_name}.",
                )

            if weekday in [5, 6]:
                days_to_mon = (7 - weekday)
                next_open = (now + timedelta(days=days_to_mon)).replace(hour=13, minute=0, second=0, microsecond=0)
                return MarketSessionInfo(
                    market_id=m_id,
                    market_name=market_name,
                    state=MarketState.WEEKEND,
                    is_trading_eligible=False,
                    current_session="Weekend Bond Market Closure",
                    time_utc=now.isoformat(),
                    next_open_utc=next_open.isoformat(),
                    next_close_utc=(next_open + timedelta(hours=9)).isoformat(),
                    is_holiday=False,
                    liquidity_rating="ILLIQUID",
                    spread_status="WIDE",
                    notes="Government and corporate bond desks closed on weekend.",
                )

            if dtime(13, 0) <= time_utc <= dtime(22, 0):
                return MarketSessionInfo(
                    market_id=m_id,
                    market_name=market_name,
                    state=MarketState.OPEN,
                    is_trading_eligible=True,
                    current_session="US Fixed Income SIFMA Hours",
                    time_utc=now.isoformat(),
                    next_open_utc=now.isoformat(),
                    next_close_utc=now.replace(hour=22, minute=0, second=0, microsecond=0).isoformat(),
                    is_holiday=False,
                    liquidity_rating="NORMAL",
                    spread_status="TIGHT",
                    notes="Treasury and SOFR curve trading active.",
                )
            else:
                next_open = (now + timedelta(days=1)).replace(hour=13, minute=0, second=0, microsecond=0) if time_utc > dtime(22, 0) else now.replace(hour=13, minute=0, second=0, microsecond=0)
                return MarketSessionInfo(
                    market_id=m_id,
                    market_name=market_name,
                    state=MarketState.CLOSED,
                    is_trading_eligible=False,
                    current_session="Overnight SIFMA Closed",
                    time_utc=now.isoformat(),
                    next_open_utc=next_open.isoformat(),
                    next_close_utc=(next_open + timedelta(hours=9)).isoformat(),
                    is_holiday=False,
                    liquidity_rating="LOW",
                    spread_status="WIDE",
                    notes="Fixed income trading resumes next business morning.",
                )

        # ---------------------------------------------------------
        # 6. CARBON MARKETS (ICE/EEX European Carbon EUAs)
        # 07:00 - 17:00 UTC, Mon-Fri
        # ---------------------------------------------------------
        if m_id == "CARBON_MARKETS":
            if date_str in cls.EU_HOLIDAYS_2026:
                h_name = cls.EU_HOLIDAYS_2026[date_str]
                return MarketSessionInfo(
                    market_id="CARBON_MARKETS",
                    market_name="Carbon Engine",
                    state=MarketState.HOLIDAY,
                    is_trading_eligible=False,
                    current_session=f"EU Holiday: {h_name}",
                    time_utc=now.isoformat(),
                    next_open_utc=(now + timedelta(days=1)).replace(hour=7, minute=0, second=0).isoformat(),
                    next_close_utc=(now + timedelta(days=1)).replace(hour=17, minute=0, second=0).isoformat(),
                    is_holiday=True,
                    holiday_name=h_name,
                    notes=f"ICE Endex / EEX closed for {h_name}.",
                )

            if weekday in [5, 6]:
                days_to_mon = (7 - weekday)
                next_open = (now + timedelta(days=days_to_mon)).replace(hour=7, minute=0, second=0, microsecond=0)
                return MarketSessionInfo(
                    market_id="CARBON_MARKETS",
                    market_name="Carbon Engine",
                    state=MarketState.WEEKEND,
                    is_trading_eligible=False,
                    current_session="Weekend Carbon Halt",
                    time_utc=now.isoformat(),
                    next_open_utc=next_open.isoformat(),
                    next_close_utc=(next_open + timedelta(hours=10)).isoformat(),
                    is_holiday=False,
                    liquidity_rating="ILLIQUID",
                    spread_status="WIDE",
                    notes="EUA allowance auction and secondary market closed on weekend.",
                )

            if dtime(7, 0) <= time_utc <= dtime(17, 0):
                return MarketSessionInfo(
                    market_id="CARBON_MARKETS",
                    market_name="Carbon Engine",
                    state=MarketState.OPEN,
                    is_trading_eligible=True,
                    current_session="ICE Endex EUA Secondary Session",
                    time_utc=now.isoformat(),
                    next_open_utc=now.isoformat(),
                    next_close_utc=now.replace(hour=17, minute=0, second=0, microsecond=0).isoformat(),
                    is_holiday=False,
                    liquidity_rating="NORMAL",
                    spread_status="TIGHT",
                    notes="EUA carbon allowance trading active.",
                )
            else:
                next_open = (now + timedelta(days=1)).replace(hour=7, minute=0, second=0, microsecond=0) if time_utc > dtime(17, 0) else now.replace(hour=7, minute=0, second=0, microsecond=0)
                return MarketSessionInfo(
                    market_id="CARBON_MARKETS",
                    market_name="Carbon Engine",
                    state=MarketState.CLOSED,
                    is_trading_eligible=False,
                    current_session="Overnight Carbon Closed",
                    time_utc=now.isoformat(),
                    next_open_utc=next_open.isoformat(),
                    next_close_utc=(next_open + timedelta(hours=10)).isoformat(),
                    is_holiday=False,
                    liquidity_rating="LOW",
                    spread_status="WIDE",
                    notes="Carbon market closed overnight.",
                )

        # Default Fallback for unknown engine
        return MarketSessionInfo(
            market_id=m_id,
            market_name=f"{m_id} Engine",
            state=MarketState.OPEN,
            is_trading_eligible=True,
            current_session="Standard Trading Session",
            time_utc=now.isoformat(),
            next_open_utc=now.isoformat(),
            next_close_utc=(now + timedelta(hours=24)).isoformat(),
            is_holiday=False,
            liquidity_rating="NORMAL",
            spread_status="NORMAL",
            notes="Default fallback session profile.",
        )

    @classmethod
    def get_all_market_sessions(cls, dt_utc: Optional[datetime] = None) -> List[MarketSessionInfo]:
        """Return session statuses for all 12 institutional market engines."""
        all_market_ids = [
            "FOREX", "CRYPTO", "EQUITIES", "ETF", "COMMODITIES",
            "INDICES", "FUTURES", "OPTIONS", "BONDS", "REITS",
            "CARBON_MARKETS", "INTEREST_RATES"
        ]
        return [cls.get_market_session(mid, dt_utc) for mid in all_market_ids]
