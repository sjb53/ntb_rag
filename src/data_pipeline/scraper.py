"""
Web scraper for Nepal tourism data collection
"""
import asyncio
import json
import logging
from typing import List, Dict, Any
import aiohttp
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import pandas as pd
from datetime import datetime
import re

logger = logging.getLogger(__name__)

class NepalTourismScraper:
    """Scraper for Nepal tourism websites"""
    
    def __init__(self, base_urls: List[str]):
        self.base_urls = base_urls
        self.visited_urls = set()
        self.tourism_data = []
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (compatible; NepalTourismBot/1.0; +https://nepaltourismguide.dev)'
        }
    
    async def scrape_site(self, url: str, session: aiohttp.ClientSession):
        """Scrape a single tourism website"""
        try:
            async with session.get(url, headers=self.headers, timeout=30) as response:
                if response.status == 200:
                    html = await response.text()
                    soup = BeautifulSoup(html, 'html.parser')
                    
                    # Extract tourism information
                    data = self.extract_tourism_data(soup, url)
                    if data:
                        self.tourism_data.append(data)
                        logger.info(f"Successfully scraped: {url}")
                    
                    # Find and follow relevant links
                    await self.extract_links(soup, url, session)
                    
        except Exception as e:
            logger.error(f"Error scraping {url}: {e}")
    
    def extract_tourism_data(self, soup: BeautifulSoup, url: str) -> Dict[str, Any]:
        """Extract structured tourism data from page"""
        data = {
            "url": url,
            "title": self.get_title(soup),
            "content": self.get_main_content(soup),
            "metadata": self.extract_metadata(soup),
            "scraped_at": datetime.now().isoformat()
        }
        
        # Extract specific tourism information
        data.update({
            "destinations": self.extract_destinations(soup),
            "activities": self.extract_activities(soup),
            "itineraries": self.extract_itineraries(soup),
            "logistics": self.extract_logistics(soup),
            "seasonal_info": self.extract_seasonal_info(soup)
        })
        
        return data
    
    def get_title(self, soup: BeautifulSoup) -> str:
        """Extract page title"""
        title_tag = soup.find('title')
        return title_tag.text.strip() if title_tag else ""
    
    def get_main_content(self, soup: BeautifulSoup) -> str:
        """Extract main content from page"""
        # Try to find main content areas
        content_selectors = [
            'main', 'article', '.content', '#content', 
            '.main-content', '.post-content', '.entry-content'
        ]
        
        for selector in content_selectors:
            content = soup.select_one(selector)
            if content:
                # Remove script and style tags
                for tag in content(['script', 'style', 'nav', 'footer']):
                    tag.decompose()
                return content.get_text(strip=True, separator='\n')
        
        # Fallback to body text
        body = soup.find('body')
        if body:
            for tag in body(['script', 'style', 'nav', 'footer', 'header']):
                tag.decompose()
            return body.get_text(strip=True, separator='\n')
        
        return ""
    
    def extract_metadata(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Extract metadata like regions, difficulty, etc."""
        metadata = {}
        
        # Look for structured data (JSON-LD, Microdata)
        json_ld = soup.find('script', type='application/ld+json')
        if json_ld:
            try:
                structured_data = json.loads(json_ld.string)
                metadata['structured_data'] = structured_data
            except:
                pass
        
        # Extract meta tags
        meta_tags = {}
        for meta in soup.find_all('meta'):
            name = meta.get('name') or meta.get('property')
            content = meta.get('content')
            if name and content:
                meta_tags[name] = content
        
        if meta_tags:
            metadata['meta_tags'] = meta_tags
        
        return metadata
    
    def extract_destinations(self, soup: BeautifulSoup) -> List[str]:
        """Extract destination names"""
        destinations = []
        
        # Look for destination-related patterns
        patterns = [
            r'\b(?:Kathmandu|Pokhara|Chitwan|Lumbini|Everest|Annapurna|Manaslu|Langtang)\b',
            r'\b(?:Valley|Circuit|Base Camp|National Park|Heritage Site)\b'
        ]
        
        text = soup.get_text()
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            destinations.extend(matches)
        
        return list(set(destinations))
    
    def extract_activities(self, soup: BeautifulSoup) -> List[str]:
        """Extract activity types"""
        activities = []
        activity_keywords = [
            'trekking', 'hiking', 'mountaineering', 'peak climbing',
            'safari', 'wildlife', 'bird watching', 'jungle tour',
            'cultural tour', 'heritage', 'temple', 'monastery',
            'adventure', 'rafting', 'kayaking', 'paragliding',
            'bungee jumping', 'mountain biking', 'zip lining'
        ]
        
        text = soup.get_text().lower()
        for activity in activity_keywords:
            if activity in text:
                activities.append(activity)
        
        return activities
    
    def extract_itineraries(self, soup: BeautifulSoup) -> List[Dict]:
        """Extract itinerary information"""
        itineraries = []
        
        # Look for itinerary patterns (day-by-day descriptions)
        day_patterns = [
            r'Day\s+\d+:.*',
            r'Day\s+\d+.*',
            r'\b\d+\s+days?\b.*itinerary',
            r'schedule.*day'
        ]
        
        text = soup.get_text()
        for pattern in day_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE | re.MULTILINE)
            for match in matches:
                itineraries.append({
                    "description": match.strip(),
                    "type": self.classify_itinerary(match)
                })
        
        return itineraries
    
    def classify_itinerary(self, text: str) -> str:
        """Classify itinerary type"""
        text_lower = text.lower()
        if any(word in text_lower for word in ['trek', 'hike', 'climb']):
            return "trekking"
        elif any(word in text_lower for word in ['tour', 'sightseeing', 'cultural']):
            return "cultural"
        elif any(word in text_lower for word in ['safari', 'wildlife', 'jungle']):
            return "adventure"
        elif any(word in text_lower for word in ['pilgrimage', 'spiritual']):
            return "religious"
        else:
            return "general"
    
    def extract_logistics(self, soup: BeautifulSoup) -> Dict:
        """Extract logistics information"""
        logistics = {}
        text = soup.get_text().lower()
        
        # Extract cost information
        cost_patterns = [
            r'\$\d+', r'USD\s+\d+', r'NPR\s+\d+', r'\d+\s+dollars',
            r'cost.*\$\d+', r'price.*\$\d+', r'budget.*\$\d+'
        ]
        
        costs = []
        for pattern in cost_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            costs.extend(matches)
        
        if costs:
            logistics['cost_mentions'] = costs
        
        # Extract duration
        duration_patterns = [
            r'\d+\s+days?', r'\d+\s+weeks?', r'\d+\s+months?',
            r'\d+-\d+\s+days?', r'\d+-\d+\s+weeks?'
        ]
        
        durations = []
        for pattern in duration_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            durations.extend(matches)
        
        if durations:
            logistics['durations'] = durations
        
        # Extract season information
        seasons = []
        season_words = ['spring', 'summer', 'autumn', 'fall', 'winter', 
                       'monsoon', 'dry season', 'wet season', 'best time']
        for season in season_words:
            if season in text:
                seasons.append(season)
        
        if seasons:
            logistics['seasons'] = seasons
        
        return logistics
    
    def extract_seasonal_info(self, soup: BeautifulSoup) -> Dict:
        """Extract seasonal recommendations"""
        seasonal_info = {}
        text = soup.get_text()
        
        # Look for seasonal advice
        season_sections = re.findall(
            r'(?:best time|season|weather).*?(?:\n\n|$)', 
            text, re.IGNORECASE | re.DOTALL
        )
        
        if season_sections:
            seasonal_info['advice'] = season_sections
        
        # Extract monthly recommendations
        months = ['january', 'february', 'march', 'april', 'may', 'june',
                 'july', 'august', 'september', 'october', 'november', 'december']
        
        month_info = {}
        for month in months:
            if month in text.lower():
                # Extract context around month mention
                pattern = r'.{0,100}' + re.escape(month) + r'.{0,100}'
                matches = re.findall(pattern, text, re.IGNORECASE)
                if matches:
                    month_info[month] = matches
        
        if month_info:
            seasonal_info['monthly'] = month_info
        
        return seasonal_info
    
    async def extract_links(self, soup: BeautifulSoup, base_url: str, session: aiohttp.ClientSession):
        """Extract and follow relevant links"""
        relevant_keywords = [
            'tour', 'trek', 'travel', 'visit', 'destination',
            'itinerary', 'guide', 'information', 'package',
            'nepal', 'himalaya', 'mountain', 'culture'
        ]
        
        for link in soup.find_all('a', href=True):
            href = link['href']
            full_url = urljoin(base_url, href)
            
            # Check if URL is relevant and not visited
            if (self.is_relevant_url(full_url, relevant_keywords) and 
                full_url not in self.visited_urls and
                urlparse(full_url).netloc == urlparse(base_url).netloc):
                
                self.visited_urls.add(full_url)
                await self.scrape_site(full_url, session)
    
    def is_relevant_url(self, url: str, keywords: List[str]) -> bool:
        """Check if URL is relevant to tourism"""
        url_lower = url.lower()
        text_lower = url_lower
        
        # Also check link text if available
        return any(keyword in text_lower for keyword in keywords)
    
    async def run(self):
        """Main scraping method"""
        async with aiohttp.ClientSession() as session:
            tasks = []
            for url in self.base_urls:
                self.visited_urls.add(url)
                task = asyncio.create_task(self.scrape_site(url, session))
                tasks.append(task)
            
            await asyncio.gather(*tasks)
        
        logger.info(f"Scraping completed. Collected {len(self.tourism_data)} pages.")
        return self.tourism_data
    
    def save_data(self, filename: str = "nepal_tourism_data.json"):
        """Save scraped data to file"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.tourism_data, f, indent=2, ensure_ascii=False)
        logger.info(f"Data saved to {filename}")

# Example usage
if __name__ == "__main__":
    import asyncio
    
    # Nepal tourism websites to scrape
    nepal_tourism_sites = [
        "https://www.welcomenepal.com",
        "https://www.nepaltourismboard.org.np",
        "https://ntb.gov.np"
    ]
    
    scraper = NepalTourismScraper(nepal_tourism_sites)
    
    # Run scraper
    asyncio.run(scraper.run())
    
    # Save data
    scraper.save_data("data/nepal_tourism_scraped.json")
    
    # Print summary
    print(f"Scraped {len(scraper.tourism_data)} pages")
    print(f"Visited {len(scraper.visited_urls)} URLs")