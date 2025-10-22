# models/source.py
NEWS_SOURCES = {
    "AI": {
        "name": "Artificial Intelligence", 
        "sources": [
            {
                "name": "AI News",
                "url": "https://artificialintelligence-news.com/",
                "rss": "https://artificialintelligence-news.com/feed/",
                "description": "Daily AI news and updates"
            },
            {
                "name": "VentureBeat AI",
                "url": "https://venturebeat.com/category/ai/", 
                "rss": "https://venturebeat.com/ai/feed/",  # Fixed RSS URL
                "description": "AI business and technology news"
            },
            {
                "name": "MIT Technology Review - AI",
                "url": "https://www.technologyreview.com/topic/artificial-intelligence/",
                "rss": "https://www.technologyreview.com/topic/artificial-intelligence/feed/",
                "description": "AI coverage from MIT"
            }
        ]
    },
    "Tech News": {
        "name": "Technology News",
        "sources": [
            {
                "name": "TechCrunch",
                "url": "https://techcrunch.com/",
                "rss": "https://techcrunch.com/feed/",
                "description": "Breaking tech news"
            },
            {
                "name": "The Verge",
                "url": "https://www.theverge.com/",
                "rss": "https://www.theverge.com/rss/index.xml", 
                "description": "Technology and culture"
            },
            {
                "name": "Ars Technica",
                "url": "https://arstechnica.com/",
                "rss": "https://feeds.arstechnica.com/arstechnica/index/",
                "description": "Tech news and analysis"
            }
        ]
    }
}