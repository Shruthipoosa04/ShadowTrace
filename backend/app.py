from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
from bs4 import BeautifulSoup
import json
import time
from datetime import datetime
import re

app = Flask(__name__)
CORS(app)

class ShadowTrace:
    def __init__(self):
        self.platforms = {
            'instagram': {
                'url': 'https://www.instagram.com/{}/',
                'weight': 25,
                'indicators': ['followers', 'posts', 'public_profile']
            },
            'twitter': {
                'url': 'https://twitter.com/{}',
                'weight': 25,
                'indicators': ['tweets', 'followers', 'public_profile']
            },
            'github': {
                'url': 'https://github.com/{}',
                'weight': 20,
                'indicators': ['repositories', 'contributions', 'profile']
            },
            'linkedin': {
                'url': 'https://www.linkedin.com/in/{}',
                'weight': 15,
                'indicators': ['connections', 'posts', 'profile']
            },
            'facebook': {
                'url': 'https://www.facebook.com/{}',
                'weight': 15,
                'indicators': ['posts', 'photos', 'public_profile']
            }
        }
        
    def verify_handle(self, username):
        """Verify if handle exists across platforms"""
        results = {}
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        for platform, data in self.platforms.items():
            try:
                url = data['url'].format(username)
                response = requests.get(url, headers=headers, timeout=5, allow_redirects=True)
                
                exists = False
                if response.status_code == 200:
                    exists = True
                elif response.status_code == 404:
                    exists = False
                else:
                    # For platforms with anti-scraping, mark as uncertain
                    exists = 'uncertain'
                
                results[platform] = {
                    'exists': exists,
                    'url': url,
                    'status_code': response.status_code
                }
                
                time.sleep(0.5)  # Rate limiting
                
            except Exception as e:
                results[platform] = {
                    'exists': 'error',
                    'url': data['url'].format(username),
                    'error': str(e)
                }
        
        return results
    
    def analyze_instagram(self, username):
        """Analyze Instagram exposure"""
        exposure_data = {
            'risk_level': 0,
            'findings': [],
            'public_info': []
        }
        
        try:
            # Note: Instagram requires authentication for detailed scraping
            # This is a simplified version - you may need Instagram API
            url = f'https://www.instagram.com/{username}/?__a=1'
            headers = {'User-Agent': 'Mozilla/5.0'}
            
            # Simulated analysis (replace with actual API calls)
            exposure_data['findings'].append('Profile is publicly accessible')
            exposure_data['public_info'].append('Username visible')
            exposure_data['risk_level'] += 30
            
        except Exception as e:
            exposure_data['findings'].append(f'Analysis limited: {str(e)}')
        
        return exposure_data
    
    def analyze_twitter(self, username):
        """Analyze Twitter/X exposure"""
        exposure_data = {
            'risk_level': 0,
            'findings': [],
            'public_info': []
        }
        
        try:
            # Twitter analysis (simplified - may need Twitter API)
            url = f'https://twitter.com/{username}'
            headers = {'User-Agent': 'Mozilla/5.0'}
            
            exposure_data['findings'].append('Profile is publicly accessible')
            exposure_data['public_info'].append('Tweets visible')
            exposure_data['risk_level'] += 25
            
        except Exception as e:
            exposure_data['findings'].append(f'Analysis limited: {str(e)}')
        
        return exposure_data
    
    def analyze_github(self, username):
        """Analyze GitHub exposure"""
        exposure_data = {
            'risk_level': 0,
            'findings': [],
            'public_info': []
        }
        
        try:
            url = f'https://api.github.com/users/{username}'
            response = requests.get(url, timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                
                if data.get('email'):
                    exposure_data['findings'].append('Email address publicly visible')
                    exposure_data['public_info'].append(f"Email: {data['email']}")
                    exposure_data['risk_level'] += 20
                
                if data.get('location'):
                    exposure_data['findings'].append('Location information public')
                    exposure_data['public_info'].append(f"Location: {data['location']}")
                    exposure_data['risk_level'] += 15
                
                if data.get('company'):
                    exposure_data['findings'].append('Company/employer visible')
                    exposure_data['public_info'].append(f"Company: {data['company']}")
                    exposure_data['risk_level'] += 10
                
                repo_count = data.get('public_repos', 0)
                if repo_count > 0:
                    exposure_data['findings'].append(f'{repo_count} public repositories found')
                    exposure_data['risk_level'] += min(repo_count * 2, 30)
                    
        except Exception as e:
            exposure_data['findings'].append(f'GitHub analysis error: {str(e)}')
        
        return exposure_data
    
    def calculate_exposure_score(self, platform_results):
        """Calculate overall exposure score"""
        total_score = 0
        platform_scores = {}
        
        for platform, data in platform_results.items():
            if data.get('exists') == True:
                base_score = self.platforms[platform]['weight']
                risk_multiplier = data.get('risk_level', 50) / 100
                platform_scores[platform] = int(base_score * risk_multiplier)
                total_score += platform_scores[platform]
        
        # Normalize to 0-100
        max_possible = sum(p['weight'] for p in self.platforms.values())
        normalized_score = min(int((total_score / max_possible) * 100), 100)
        
        return {
            'overall_score': normalized_score,
            'platform_scores': platform_scores,
            'risk_category': self.get_risk_category(normalized_score)
        }
    
    def get_risk_category(self, score):
        """Categorize risk level"""
        if score < 30:
            return 'Low'
        elif score < 60:
            return 'Medium'
        elif score < 80:
            return 'High'
        else:
            return 'Critical'
    
    def generate_tips(self, platform_results, exposure_score):
        """Generate personalized security tips"""
        tips = []
        score = exposure_score['overall_score']
        
        # General tips based on score
        if score > 70:
            tips.append({
                'priority': 'high',
                'tip': 'Your digital footprint is extensive. Consider making some profiles private.',
                'action': 'Review privacy settings on all platforms immediately'
            })
        
        # Platform-specific tips
        for platform, data in platform_results.items():
            if data.get('exists') == True:
                if platform == 'instagram':
                    tips.append({
                        'priority': 'medium',
                        'tip': 'Instagram profile detected',
                        'action': 'Set profile to private, review tagged photos, disable location services'
                    })
                
                elif platform == 'twitter':
                    tips.append({
                        'priority': 'medium',
                        'tip': 'Twitter/X profile found',
                        'action': 'Enable protected tweets, review followers, limit location sharing'
                    })
                
                elif platform == 'github':
                    if data.get('public_info'):
                        tips.append({
                            'priority': 'high',
                            'tip': 'GitHub profile exposes personal information',
                            'action': 'Remove email, location, and company info from public profile'
                        })
                
                elif platform == 'linkedin':
                    tips.append({
                        'priority': 'low',
                        'tip': 'LinkedIn profile is professional but public',
                        'action': 'Review who can see your connections and activity'
                    })
        
        # Add general best practices
        tips.extend([
            {
                'priority': 'medium',
                'tip': 'Use strong, unique passwords',
                'action': 'Enable 2FA on all accounts, use a password manager'
            },
            {
                'priority': 'medium',
                'tip': 'Limit personal information sharing',
                'action': 'Avoid posting real-time location, phone numbers, or addresses'
            },
            {
                'priority': 'low',
                'tip': 'Regular digital hygiene',
                'action': 'Audit your online presence quarterly, remove old unused accounts'
            }
        ])
        
        return tips

# Initialize analyzer
analyzer = ShadowTrace()

@app.route('/api/analyze', methods=['POST'])
def analyze_footprint():
    """Main endpoint for digital footprint analysis"""
    try:
        data = request.get_json()
        username = data.get('username', '').strip()
        
        if not username:
            return jsonify({'error': 'Username is required'}), 400
        
        # Verify handle across platforms
        verification_results = analyzer.verify_handle(username)
        
        # Detailed analysis for confirmed platforms
        platform_analysis = {}
        for platform, verify_data in verification_results.items():
            if verify_data.get('exists') == True:
                if platform == 'instagram':
                    platform_analysis[platform] = analyzer.analyze_instagram(username)
                elif platform == 'twitter':
                    platform_analysis[platform] = analyzer.analyze_twitter(username)
                elif platform == 'github':
                    platform_analysis[platform] = analyzer.analyze_github(username)
                else:
                    platform_analysis[platform] = {
                        'risk_level': 40,
                        'findings': ['Profile exists and is public'],
                        'public_info': []
                    }
        
        # Merge analysis results
        for platform in platform_analysis:
            verification_results[platform].update(platform_analysis[platform])
        
        # Calculate exposure score
        exposure_score = analyzer.calculate_exposure_score(verification_results)
        
        # Generate personalized tips
        security_tips = analyzer.generate_tips(verification_results, exposure_score)
        
        # Prepare pie chart data
        chart_data = {
            'labels': [],
            'values': [],
            'colors': ['#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0', '#9966FF']
        }
        
        for platform, score in exposure_score['platform_scores'].items():
            if score > 0:
                chart_data['labels'].append(platform.capitalize())
                chart_data['values'].append(score)
        
        return jsonify({
            'success': True,
            'username': username,
            'timestamp': datetime.now().isoformat(),
            'platforms': verification_results,
            'exposure_score': exposure_score,
            'chart_data': chart_data,
            'security_tips': security_tips
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'running', 'service': 'ShadowTrace API'})

if __name__ == '__main__':
    app.run(debug=True, port=5000)