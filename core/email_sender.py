# core/email_sender.py
import os
import smtplib
import re
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from dotenv import load_dotenv
from supabase import create_client
from datetime import datetime
from core.analytics import recorder as analytics_recorder

class EmailSender:
    def __init__(self):
        load_dotenv()
        self.supabase = create_client(
            os.getenv('SUPABASE_URL'),
            os.getenv('SUPABASE_KEY')
        )
        
        # SMTP Configuration
        self.smtp_host = os.getenv('SMTP_HOST', 'smtp.mailersend.net')
        self.smtp_port = int(os.getenv('SMTP_PORT', 587))
        self.smtp_username = os.getenv('SMTP_USERNAME')
        self.smtp_password = os.getenv('SMTP_PASSWORD')
        self.sender_email = os.getenv('SENDER_EMAIL')
    
    def send_newsletter(self, draft_content, subject_line=None, subscriber_group="all"):
        """Send newsletter via SMTP"""
        print("📤 Sending newsletter via SMTP...")
        
        if not all([self.smtp_username, self.smtp_password, self.sender_email]):
            raise Exception("SMTP configuration missing")
        
        # Get subscribers
        subscribers = self._get_subscribers(subscriber_group)
        if not subscribers:
            raise Exception("No subscribers found")
        
        # Prepare subject
        if not subject_line:
            subject_line = self._extract_subject_from_draft(draft_content)
        
        # Connect to SMTP server and send
        sent_count = 0
        try:
            server = smtplib.SMTP(self.smtp_host, self.smtp_port)
            server.starttls()
            server.login(self.smtp_username, self.smtp_password)
            
            for subscriber in subscribers:
                try:
                    self._send_single_email_smtp(server, subscriber, subject_line, draft_content)
                    sent_count += 1
                    print(f"   ✅ Sent to: {subscriber['email']}")
                except Exception as e:
                    print(f"   ❌ Failed to send to {subscriber['email']}: {e}")
            
            server.quit()
            
        except Exception as e:
            raise Exception(f"SMTP connection failed: {e}")
        
        # Log the sending
        self._log_newsletter_send(subject_line, sent_count, len(subscribers))
        print(f"🎉 Newsletter sent to {sent_count}/{len(subscribers)} subscribers")
        return sent_count
    
    def _send_single_email_smtp(self, server, subscriber, subject, content):
        """Send single email via SMTP"""
        msg = MIMEMultipart('alternative')
        msg['Subject'] = subject
        msg['From'] = f"CreatorPulse <{self.sender_email}>"
        msg['To'] = subscriber['email']
        
        html_content = self._format_html_content(content)
        plaintext_content = self._format_plaintext_content(content)
        
        msg.attach(MIMEText(plaintext_content, 'plain'))
        msg.attach(MIMEText(html_content, 'html'))
        
        server.send_message(msg)
    
    def _get_subscribers(self, group="all"):
        """Get subscriber list from database"""
        try:
            if group == "all":
                response = self.supabase.table('subscribers').select('*').eq('is_active', True).execute()
            else:
                response = self.supabase.table('subscribers').select('*').eq('is_active', True).eq('subscriber_group', group).execute()
            return response.data
        except Exception as e:
            print(f"⚠️  Subscriber query failed: {e}")
            return []
    
    def _format_html_content(self, content):
        """Convert markdown content to HTML while preserving structure"""
        html_content = content
        
        # Convert headers first (in order of importance)
        html_content = re.sub(r'^# (.*?)$', r'<h1 style="color: #2563eb; font-size: 24px; margin-bottom: 20px; border-bottom: 2px solid #e5e7eb; padding-bottom: 10px;">\1</h1>', html_content, flags=re.MULTILINE)
        html_content = re.sub(r'^## (.*?)$', r'<h2 style="color: #1e40af; font-size: 20px; margin-top: 25px; margin-bottom: 15px;">\1</h2>', html_content, flags=re.MULTILINE)
        html_content = re.sub(r'^### (.*?)$', r'<h3 style="color: #374151; font-size: 18px; margin-top: 20px; margin-bottom: 10px;">\1</h3>', html_content, flags=re.MULTILINE)
        
        # Convert ALL numbered lists and bullet points in Top Stories to proper HTML numbered lists
        lines = html_content.split('\n')
        in_top_stories = False
        formatted_content = []
        list_items = []
        in_list = False
        
        for line in lines:
            # Check if we're entering Top Stories section
            if 'Top Stories' in line and ('##' in line or '**Top Stories**' in line):
                in_top_stories = True
                formatted_content.append(line)
                continue
            # Check if we're leaving Top Stories section (next header)
            elif in_top_stories and (line.strip().startswith('##') or line.strip().startswith('###') or 'Trends to Watch' in line or '**Trends' in line):
                in_top_stories = False
                # Process any remaining list items
                if list_items:
                    formatted_content.extend(self._create_numbered_list(list_items))
                    list_items = []
                in_list = False
                formatted_content.append(line)
                continue
            
            if in_top_stories:
                # Check for numbered lists (1., 2., 3.) OR bullet points (-, *)
                if re.match(r'^(\d+\.\s+|- |\*\s+)', line.strip()):
                    if not in_list:
                        in_list = True
                    # Extract the content after the number/bullet
                    list_item = re.sub(r'^(\d+\.\s+|- |\*\s+)', '', line.strip())
                    list_items.append(list_item)
                else:
                    # If we were in a list and now we're not, process the list
                    if list_items:
                        formatted_content.extend(self._create_numbered_list(list_items))
                        list_items = []
                        in_list = False
                    formatted_content.append(line)
            else:
                formatted_content.append(line)
        
        # Process any final list items
        if list_items:
            formatted_content.extend(self._create_numbered_list(list_items))
        
        html_content = '\n'.join(formatted_content)
        
        # Convert markdown links to HTML
        html_content = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2" style="color: #2563eb; text-decoration: none;">\1</a>', html_content)
        
        # Convert bold text
        html_content = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', html_content)
        
        # Convert italic text
        html_content = re.sub(r'\*(.*?)\*', r'<em>\1</em>', html_content)
        
        # Convert line breaks - preserve paragraphs
        html_content = re.sub(r'\n\n+', r'</p><p style="margin-bottom: 15px; line-height: 1.6;">', html_content)
        html_content = re.sub(r'\n', r'<br>', html_content)
        
        # Wrap the entire content in paragraphs
        html_content = f'<p style="margin-bottom: 15px; line-height: 1.6;">{html_content}</p>'
        
        # Clean up any empty paragraphs
        html_content = re.sub(r'<p[^>]*>\s*</p>', '', html_content)
        
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <style>
                body {{ 
                    font-family: Arial, sans-serif; 
                    line-height: 1.6; 
                    color: #333; 
                    max-width: 600px; 
                    margin: 0 auto; 
                    padding: 20px;
                    background: #ffffff;
                }}
                h1 {{ 
                    color: #2563eb; 
                    font-size: 24px; 
                    margin-bottom: 20px; 
                    border-bottom: 2px solid #e5e7eb; 
                    padding-bottom: 10px;
                }}
                h2 {{ 
                    color: #1e40af; 
                    font-size: 20px; 
                    margin-top: 25px; 
                    margin-bottom: 15px;
                }}
                h3 {{ 
                    color: #374151; 
                    font-size: 18px; 
                    margin-top: 20px; 
                    margin-bottom: 10px;
                }}
                p {{ 
                    margin-bottom: 15px; 
                    line-height: 1.6;
                }}
                ol {{ 
                    margin: 15px 0; 
                    padding-left: 25px;
                }}
                li {{ 
                    margin-bottom: 12px; 
                    line-height: 1.5;
                }}
                a {{ 
                    color: #2563eb; 
                    text-decoration: none; 
                }}
                a:hover {{ 
                    text-decoration: underline; 
                }}
                .footer {{ 
                    margin-top: 30px; 
                    padding-top: 20px; 
                    border-top: 1px solid #e5e7eb; 
                    color: #6b7280; 
                    font-size: 14px; 
                }}
            </style>
        </head>
        <body>
            {html_content}
            <div class="footer">
                <p>Sent via CreatorPulse • Curated by Vishw</p>
            </div>
        </body>
        </html>
        """
    
    def _create_numbered_list(self, list_items):
        """Convert list items to numbered list HTML"""
        result = ['<ol style="margin: 15px 0; padding-left: 25px;">']
        for item in list_items:
            result.append(f'<li style="margin-bottom: 12px; line-height: 1.5;">{item}</li>')
        result.append('</ol>')
        return result
    
    def _format_plaintext_content(self, content):
        """Create plaintext version that preserves structure"""
        plaintext = content
        
        # Convert markdown links to plaintext
        plaintext = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'\1: \2', plaintext)
        
        # Ensure numbered lists in Top Stories section
        lines = plaintext.split('\n')
        in_top_stories = False
        formatted_content = []
        item_number = 1
        
        for line in lines:
            if 'Top Stories' in line:
                in_top_stories = True
                formatted_content.append(line)
                item_number = 1
                continue
            elif in_top_stories and (line.strip().startswith('##') or line.strip().startswith('###') or 'Trends to Watch' in line):
                in_top_stories = False
                formatted_content.append(line)
                continue
            
            if in_top_stories and re.match(r'^(\d+\.\s+|- |\*\s+)', line.strip()):
                # Convert to consistent numbering
                list_item = re.sub(r'^(\d+\.\s+|- |\*\s+)', f'{item_number}. ', line.strip())
                formatted_content.append(list_item)
                item_number += 1
            else:
                formatted_content.append(line)
        
        plaintext = '\n'.join(formatted_content)
        
        # Remove markdown formatting but keep structure
        plaintext = re.sub(r'^#+\s+', '', plaintext, flags=re.MULTILINE)
        plaintext = re.sub(r'\*\*(.*?)\*\*', r'\1', plaintext)
        plaintext = re.sub(r'\*(.*?)\*', r'\1', plaintext)
        
        return plaintext
    
    def _extract_subject_from_draft(self, draft_content):
        """Extract subject from draft"""
        lines = draft_content.split('\n')
        for line in lines:
            if line.strip().startswith('Subject:') or line.strip().startswith('#'):
                subject = line.replace('Subject:', '').replace('#', '').strip()
                if subject and len(subject) > 10:
                    return subject[:50]
        return f"CreatorPulse Newsletter - {datetime.now().strftime('%B %d, %Y')}"
    
    def _log_newsletter_send(self, subject, sent_count, total_subscribers):
        """Log sending activity"""
        try:
            log_data = {
                'subject': subject,
                'sent_count': sent_count,
                'total_subscribers': total_subscribers
            }
            self.supabase.table('newsletter_logs').insert(log_data).execute()
        except Exception as e:
            print(f"⚠️  Failed to log sending activity: {e}")
        finally:
            # Record analytics event for sends (will fallback to local file if Supabase not available)
            try:
                analytics_recorder.record_event('email_sent', {
                    'subject': subject,
                    'sent_count': sent_count,
                    'total_subscribers': total_subscribers,
                    'timestamp': datetime.utcnow().isoformat()
                })
            except Exception:
                # Best-effort only
                pass

def send_newsletter_draft(draft_content, subject=None):
    sender = EmailSender()
    return sender.send_newsletter(draft_content, subject)