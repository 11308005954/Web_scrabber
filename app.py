# Main Flask app entry point

from flask import Flask, render_template, request, redirect, url_for, session
from scraper.scraper import scrape_website
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this-in-production'

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        url = request.form.get('url')
        keyword = request.form.get('keyword')
        
        # Store the extraction parameters in session
        session['url'] = url
        session['keyword'] = keyword
        session['extraction_time'] = datetime.now().strftime('%B %d, %Y at %I:%M %p')
        
        # Perform scraping
        results = scrape_website(url, keyword)
        
        # Store results in session
        session['results'] = results
        
        # Redirect to results page
        return redirect(url_for('results'))
    
    return render_template('index.html')

@app.route('/results')
def results():
    # Get results from session
    results = session.get('results')
    url = session.get('url')
    keyword = session.get('keyword')
    extraction_time = session.get('extraction_time')
    
    if not results:
        # If no results in session, redirect back to home
        return redirect(url_for('index'))
    
    return render_template('results.html', results=results, url=url, keyword=keyword, extraction_time=extraction_time)

@app.route('/new-extraction')
def new_extraction():
    # Clear session and redirect to home
    session.clear()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)
