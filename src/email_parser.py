"""
Email Parser Module
Handles parsing of Gmail message objects into structured data
"""

from datetime import datetime
from html import unescape
import re


class EmailParser:
    """Parser for Gmail message objects"""
    
    @staticmethod
    def parse_message(message):
        """
        Parse a Gmail message object into a structured dictionary
        
        Args:
            message: Gmail API message object
            
        Returns:
            Dictionary with keys: from, subject, date, content, message_id
        """
        headers = message['payload']['headers']
        
        # Extract headers
        from_email = EmailParser._get_header(headers, 'From')
        subject = EmailParser._get_header(headers, 'Subject')
        date_str = EmailParser._get_header(headers, 'Date')
        message_id = message['id']
        
        # Parse the date
        date = EmailParser._parse_date(date_str)
        
        return {
            'from': from_email,
            'subject': subject,
            'date': date,
            'message_id': message_id
        }
    
    @staticmethod
    def _get_header(headers, name):
        """
        Extract a specific header value from email headers
        
        Args:
            headers: List of header dictionaries
            name: Header name to extract
            
        Returns:
            Header value or empty string if not found
        """
        for header in headers:
            if header['name'].lower() == name.lower():
                return header['value']
        return ""
    
    @staticmethod
    def _parse_date(date_str):
        """
        Parse email date string into a readable format
        
        Args:
            date_str: Date string from email header
            
        Returns:
            Formatted date string (YYYY-MM-DD HH:MM:SS)
        """
        if not date_str:
            return ""
        
        try:
            # Email dates can be in various formats
            # Common format: "Tue, 14 Jan 2026 10:30:00 +0530"
            
            # Remove day of week if present
            date_str = re.sub(r'^[A-Za-z]{3},\s*', '', date_str)
            
            # Remove timezone info for simplicity
            date_str = re.sub(r'\s*[\+\-]\d{4}.*$', '', date_str)
            date_str = re.sub(r'\s*\([A-Z]{3,5}\).*$', '', date_str)
            
            # Try common date formats
            formats = [
                '%d %b %Y %H:%M:%S',
                '%d %B %Y %H:%M:%S',
                '%Y-%m-%d %H:%M:%S',
            ]
            
            for fmt in formats:
                try:
                    dt = datetime.strptime(date_str.strip(), fmt)
                    return dt.strftime('%Y-%m-%d %H:%M:%S')
                except ValueError:
                    continue
            
            # If all parsing fails, return original
            return date_str.strip()
        
        except Exception as e:
            print(f"Error parsing date '{date_str}': {e}")
            return date_str
    
    @staticmethod
    def clean_body(body):
        """
        Clean email body text
        
        Args:
            body: Raw email body text
            
        Returns:
            Cleaned body text
        """
        if not body:
            return ""
        
        # Unescape HTML entities
        body = unescape(body)
        
        # Remove excessive whitespace
        body = re.sub(r'\n{3,}', '\n\n', body)
        body = re.sub(r' {2,}', ' ', body)
        
        # Trim
        body = body.strip()
        
        # Limit length if too long (optional)
        max_length = 5000
        if len(body) > max_length:
            body = body[:max_length] + "... [truncated]"
        
        return body
    
    @staticmethod
    def extract_plain_text_from_html(html_content):
        """
        Convert HTML email content to plain text
        
        Args:
            html_content: HTML string
            
        Returns:
            Plain text string
        """
        if not html_content:
            return ""
        
        try:
            # Simple HTML stripping (for better results, could use BeautifulSoup)
            # Remove script and style tags
            text = re.sub(r'<script[^>]*>.*?</script>', '', html_content, flags=re.DOTALL | re.IGNORECASE)
            text = re.sub(r'<style[^>]*>.*?</style>', '', text, flags=re.DOTALL | re.IGNORECASE)
            
            # Remove HTML tags
            text = re.sub(r'<[^>]+>', '', text)
            
            # Decode HTML entities
            text = unescape(text)
            
            # Clean up whitespace
            text = re.sub(r'\n{3,}', '\n\n', text)
            text = re.sub(r' {2,}', ' ', text)
            
            return text.strip()
        
        except Exception as e:
            print(f"Error converting HTML to text: {e}")
            return html_content
    
    @staticmethod
    def format_for_sheet(parsed_data, body):
        """
        Format parsed email data into a row for Google Sheets
        
        Args:
            parsed_data: Dictionary from parse_message()
            body: Email body text
            
        Returns:
            List in the format [From, Subject, Date, Content]
        """
        return [
            parsed_data['from'],
            parsed_data['subject'],
            parsed_data['date'],
            EmailParser.clean_body(body)
        ]