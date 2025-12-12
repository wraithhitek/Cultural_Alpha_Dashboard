"""
Curated Brand-Drop Events Dataset

This module contains the curated dataset of famous songs that mention specific brands,
along with their corresponding stock tickers and release dates.
"""

from datetime import datetime
from typing import List, Dict, Optional
from .data_models import DropEvent


# Curated dataset of brand-drop events
BRAND_DROP_EVENTS: List[DropEvent] = [
    # Hip-Hop & Rap Brand Mentions
    DropEvent(
        id="sicko-mode-nike",
        song_title="Sicko Mode",
        artist="Travis Scott",
        brand_name="Nike",
        stock_ticker="NKE",
        release_date=datetime(2018, 8, 3),
        description="Travis Scott's hit featuring Nike references and collaborations"
    ),
    
    DropEvent(
        id="tom-ford-el",
        song_title="Tom Ford",
        artist="Jay-Z",
        brand_name="Tom Ford (Estee Lauder)",
        stock_ticker="EL",
        release_date=datetime(2013, 7, 4),
        description="Jay-Z's luxury brand anthem celebrating high-end fashion"
    ),
    
    DropEvent(
        id="versace-migos",
        song_title="Versace",
        artist="Migos",
        brand_name="Capri Holdings (Versace)",
        stock_ticker="CPRI",
        release_date=datetime(2013, 7, 8),
        description="Migos' viral celebration of the luxury fashion house"
    ),
    
    DropEvent(
        id="gucci-gang-lil-pump",
        song_title="Gucci Gang",
        artist="Lil Pump",
        brand_name="Kering (Gucci)",
        stock_ticker="KER.PA",
        release_date=datetime(2017, 8, 30),
        description="Viral hit with repeated Gucci brand mentions"
    ),
    
    DropEvent(
        id="christian-dior-denim-flow",
        song_title="Christian Dior Denim Flow",
        artist="Kanye West",
        brand_name="LVMH (Christian Dior)",
        stock_ticker="MC.PA",
        release_date=datetime(2010, 8, 30),
        description="Kanye's tribute to luxury fashion house Christian Dior"
    ),
    
    # Luxury & Fashion
    DropEvent(
        id="chanel-frank-ocean",
        song_title="Chanel",
        artist="Frank Ocean",
        brand_name="Chanel",
        stock_ticker="MC.PA",  # LVMH owns part of Chanel's beauty division
        release_date=datetime(2017, 2, 28),
        description="Frank Ocean's ode to the iconic fashion house"
    ),
    
    DropEvent(
        id="prada-cassie",
        song_title="Me & U",
        artist="Cassie",
        brand_name="Prada",
        stock_ticker="1913.HK",
        release_date=datetime(2006, 4, 25),
        description="R&B hit with luxury fashion references"
    ),
    
    # Automotive
    DropEvent(
        id="ferrari-the-weeknd",
        song_title="Starboy",
        artist="The Weeknd ft. Daft Punk",
        brand_name="Ferrari",
        stock_ticker="RACE",
        release_date=datetime(2016, 9, 22),
        description="Chart-topper featuring luxury car brand mentions"
    ),
    
    DropEvent(
        id="lamborghini-mercy-kanye",
        song_title="Mercy",
        artist="Kanye West, Big Sean, Pusha T, 2 Chainz",
        brand_name="Lamborghini (Volkswagen)",
        stock_ticker="VOW3.DE",
        release_date=datetime(2012, 4, 6),
        description="Hip-hop anthem celebrating luxury automobiles"
    ),
    
    # Technology & Lifestyle
    DropEvent(
        id="apple-bottom-jeans",
        song_title="Low",
        artist="Flo Rida ft. T-Pain",
        brand_name="Apple Inc.",
        stock_ticker="AAPL",
        release_date=datetime(2007, 10, 9),
        description="Chart-topping hit with Apple brand reference"
    ),
    
    DropEvent(
        id="rolex-ayo-teo",
        song_title="Rolex",
        artist="Ayo & Teo",
        brand_name="Rolex (Richemont)",
        stock_ticker="CFR.SW",
        release_date=datetime(2017, 2, 15),
        description="Viral dance hit celebrating luxury timepieces"
    ),
    
    # Alcohol & Beverages
    DropEvent(
        id="cristal-jay-z",
        song_title="Show Me What You Got",
        artist="Jay-Z",
        brand_name="Cristal (LVMH)",
        stock_ticker="MC.PA",
        release_date=datetime(2006, 9, 8),
        description="Hip-hop track featuring luxury champagne brand"
    ),
    
    DropEvent(
        id="hennessy-2pac",
        song_title="Hennessy",
        artist="2Pac",
        brand_name="Hennessy (LVMH)",
        stock_ticker="MC.PA",
        release_date=datetime(1996, 11, 5),
        description="Classic rap track celebrating cognac brand"
    ),
    
    # Sports & Lifestyle
    DropEvent(
        id="adidas-korn",
        song_title="A.D.I.D.A.S.",
        artist="Korn",
        brand_name="Adidas",
        stock_ticker="ADS.DE",
        release_date=datetime(1996, 10, 15),
        description="Rock anthem with sports brand reference"
    ),
    
    DropEvent(
        id="reebok-50-cent",
        song_title="Reebok Commercial",
        artist="50 Cent",
        brand_name="Reebok (Adidas)",
        stock_ticker="ADS.DE",
        release_date=datetime(2003, 2, 6),
        description="Commercial tie-in with athletic brand"
    ),
    
    # Additional Luxury Brands
    DropEvent(
        id="cartier-tyga",
        song_title="Cartier",
        artist="Tyga",
        brand_name="Cartier (Richemont)",
        stock_ticker="CFR.SW",
        release_date=datetime(2019, 5, 23),
        description="Hip-hop track celebrating luxury jewelry brand"
    ),
    
    DropEvent(
        id="balenciaga-cardi-b",
        song_title="I Like It",
        artist="Cardi B, Bad Bunny & J Balvin",
        brand_name="Balenciaga (Kering)",
        stock_ticker="KER.PA",
        release_date=datetime(2018, 5, 25),
        description="Latin trap hit with luxury fashion references"
    ),
    
    DropEvent(
        id="louis-vuitton-kanye",
        song_title="Louis Vuitton Don",
        artist="Kanye West",
        brand_name="Louis Vuitton (LVMH)",
        stock_ticker="MC.PA",
        release_date=datetime(2007, 12, 18),
        description="Kanye's celebration of luxury fashion house"
    ),
    
    DropEvent(
        id="bentley-wiz-khalifa",
        song_title="We Dem Boyz",
        artist="Wiz Khalifa",
        brand_name="Bentley (Volkswagen)",
        stock_ticker="VOW3.DE",
        release_date=datetime(2014, 2, 11),
        description="Hip-hop anthem with luxury car brand mentions"
    )
]


class DropEventManager:
    """Manager class for handling drop events dataset operations"""
    
    @staticmethod
    def get_all_events() -> List[DropEvent]:
        """
        Get all available drop events.
        
        Returns:
            List[DropEvent]: Complete list of curated drop events
        """
        return BRAND_DROP_EVENTS.copy()
    
    @staticmethod
    def get_event_by_id(event_id: str) -> Optional[DropEvent]:
        """
        Get a specific drop event by its ID.
        
        Args:
            event_id: Unique identifier for the event
            
        Returns:
            DropEvent or None: The matching event or None if not found
        """
        for event in BRAND_DROP_EVENTS:
            if event.id == event_id:
                return event
        return None
    
    @staticmethod
    def get_events_by_ticker(ticker: str) -> List[DropEvent]:
        """
        Get all events for a specific stock ticker.
        
        Args:
            ticker: Stock ticker symbol
            
        Returns:
            List[DropEvent]: Events matching the ticker
        """
        return [event for event in BRAND_DROP_EVENTS if event.stock_ticker == ticker]
    
    @staticmethod
    def validate_event_data(event: DropEvent) -> bool:
        """
        Validate that a drop event has proper data.
        
        Args:
            event: The drop event to validate
            
        Returns:
            bool: True if valid, False otherwise
        """
        return event.validate()
    
    @staticmethod
    def get_events_as_dict() -> Dict[str, DropEvent]:
        """
        Get events as a dictionary keyed by ID for easy lookup.
        
        Returns:
            Dict[str, DropEvent]: Events dictionary
        """
        return {event.id: event for event in BRAND_DROP_EVENTS}
    
    @staticmethod
    def get_event_display_names() -> List[str]:
        """
        Get formatted display names for all events.
        
        Returns:
            List[str]: Display names for dropdown selection
        """
        return [str(event) for event in BRAND_DROP_EVENTS]