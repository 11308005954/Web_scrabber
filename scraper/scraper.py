import requests
from bs4 import BeautifulSoup
import re
from urllib.parse import urlparse

def clean_text(text):
    return '\n'.join(line.strip() for line in text.splitlines() if line.strip())

def scrape_website(url, keyword=None):
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Extract website metadata
        website_info = extract_website_info(soup, url)
        
        # Extract main content
        text = soup.get_text()
        cleaned = clean_text(text)
        
        if keyword:
            content_results = [line for line in cleaned.split('\n') if keyword.lower() in line.lower()]
        else:
            # Limit results to avoid overwhelming output
            content_lines = cleaned.split('\n')
            content_results = content_lines[:50] if len(content_lines) > 50 else content_lines
        
        # Combine website info with content results
        results = {
            'website_info': website_info,
            'content': content_results,
            'total_lines': len(cleaned.split('\n')),
            'keyword_matches': len(content_results) if keyword else None
        }
        
        return results
    except Exception as e:
        return {
            'website_info': {'error': f"Error: {e}"},
            'content': [],
            'total_lines': 0,
            'keyword_matches': 0
        }

def extract_website_info(soup, url):
    """Extract metadata and information about the website"""
    info = {}
    
    # Website name/title
    title_tag = soup.find('title')
    info['title'] = title_tag.get_text().strip() if title_tag else 'No title found'
    
    # Meta description
    meta_desc = soup.find('meta', attrs={'name': 'description'})
    if not meta_desc:
        meta_desc = soup.find('meta', attrs={'property': 'og:description'})
    info['description'] = meta_desc.get('content', 'No description available').strip() if meta_desc else 'No description available'
    
    # Website domain
    parsed_url = urlparse(url)
    info['domain'] = parsed_url.netloc
    info['url'] = url
    
    # Meta keywords
    meta_keywords = soup.find('meta', attrs={'name': 'keywords'})
    info['keywords'] = meta_keywords.get('content', 'No keywords found').strip() if meta_keywords else 'No keywords found'
    
    # Open Graph information
    og_title = soup.find('meta', attrs={'property': 'og:title'})
    og_type = soup.find('meta', attrs={'property': 'og:type'})
    info['og_title'] = og_title.get('content', '').strip() if og_title else ''
    info['og_type'] = og_type.get('content', '').strip() if og_type else ''
    
    # Count important elements
    info['headings_count'] = len(soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6']))
    info['paragraphs_count'] = len(soup.find_all('p'))
    info['links_count'] = len(soup.find_all('a'))
    info['images_count'] = len(soup.find_all('img'))
    
    # Extract main headings
    main_headings = []
    for heading in soup.find_all(['h1', 'h2'], limit=5):
        heading_text = heading.get_text().strip()
        if heading_text and len(heading_text) > 3:
            main_headings.append(heading_text)
    info['main_headings'] = main_headings
    
    return info
