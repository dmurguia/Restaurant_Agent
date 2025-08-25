import asyncio
import json
import re
from typing import Dict, Any, Optional, List
from datetime import datetime
import os
from dotenv import load_dotenv
import openai

load_dotenv()

class CallService:
    def __init__(self):
        # Initialize OpenAI client only if API key is available
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key and api_key != "your_openai_api_key_here":
            try:
                self.openai_client = openai.OpenAI(api_key=api_key)
                self.use_openai = True
            except:
                self.openai_client = None
                self.use_openai = False
        else:
            self.openai_client = None
            self.use_openai = False
        
        # Mock restaurant phone numbers for demonstration
        self.restaurant_phones = {
            "Bella Italia": "(555) 123-4567",
            "Trattoria Roma": "(555) 987-6543",
            "Pasta Palace": "(555) 456-7890",
            "Steak House": "(555) 321-0987",
            "Sushi Bar": "(555) 654-3210"
        }
        
        # Call templates for different scenarios
        self.call_templates = {
            "reservation_check": {
                "greeting": "Hello, I'm calling to check reservation availability for {restaurant_name}.",
                "request": "I'm looking for a table for {party_size} people on {date} at {time}.",
                "questions": [
                    "Do you have any availability around that time?",
                    "What are your available times for that date?",
                    "Do you have any special requirements or dress code?",
                    "What's your cancellation policy?"
                ],
                "closing": "Thank you for your time. I'll call back to confirm the reservation."
            },
            "general_inquiry": {
                "greeting": "Hello, I'm calling {restaurant_name} with a few questions.",
                "request": "I'm interested in learning more about your restaurant.",
                "questions": [
                    "What are your hours of operation?",
                    "Do you take reservations?",
                    "What type of cuisine do you specialize in?",
                    "Do you have any special events or promotions?",
                    "What's your price range?"
                ],
                "closing": "Thank you for the information. I appreciate your time."
            }
        }

    async def make_call(
        self,
        restaurant_name: str,
        phone_number: str,
        date: str,
        time: str,
        party_size: int,
        special_requests: Optional[str] = None
    ) -> Dict[str, Any]:
        """Make an AI-assisted call to a restaurant"""
        
        try:
            # Validate inputs
            if not restaurant_name or not phone_number:
                raise ValueError("Restaurant name and phone number are required")
            
            # Generate call script
            call_script = self._generate_call_script(
                restaurant_name, date, time, party_size, special_requests
            )
            
            # Simulate the call (in production, this would integrate with Twilio or similar)
            call_result = await self._simulate_call(restaurant_name, phone_number, call_script)
            
            return {
                "status": "completed",
                "restaurant": restaurant_name,
                "phone_number": phone_number,
                "call_script": call_script,
                "call_result": call_result,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            return {
                "status": "failed",
                "error": str(e),
                "restaurant": restaurant_name,
                "phone_number": phone_number,
                "timestamp": datetime.now().isoformat()
            }

    def _generate_call_script(
        self,
        restaurant_name: str,
        date: str,
        time: str,
        party_size: int,
        special_requests: Optional[str] = None
    ) -> Dict[str, Any]:
        """Generate a call script using AI or fallback to template"""
        
        if self.use_openai and self.openai_client:
            try:
                # Create the prompt for the AI
                prompt = f"""
                Generate a natural, conversational call script for calling {restaurant_name} to make a reservation.
                
                Details:
                - Date: {date}
                - Time: {time}
                - Party size: {party_size} people
                - Special requests: {special_requests or 'None'}
                
                The script should include:
                1. A polite greeting
                2. Clear request for reservation
                3. Backup time options if the requested time isn't available
                4. Questions about any special requirements
                5. Confirmation of details
                6. Polite closing
                
                Make it sound natural and conversational, not robotic.
                """
                
                response = self.openai_client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": "You are a helpful assistant that creates natural, conversational call scripts for restaurant reservations."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.7
                )
                
                script_text = response.choices[0].message.content
                
                # Structure the script
                script = {
                    "greeting": self._extract_greeting(script_text),
                    "main_request": self._extract_main_request(script_text),
                    "backup_options": self._extract_backup_options(script_text),
                    "questions": self._extract_questions(script_text),
                    "closing": self._extract_closing(script_text),
                    "full_script": script_text
                }
                
                return script
                
            except Exception as e:
                # Fallback to template-based script
                return self._generate_template_script(restaurant_name, date, time, party_size, special_requests)
        else:
            # Use template-based script when OpenAI is not available
            return self._generate_template_script(restaurant_name, date, time, party_size, special_requests)

    def _generate_template_script(
        self,
        restaurant_name: str,
        date: str,
        time: str,
        party_size: int,
        special_requests: Optional[str] = None
    ) -> Dict[str, Any]:
        """Generate a script using predefined templates"""
        
        template = self.call_templates["reservation_check"]
        
        script = {
            "greeting": template["greeting"].format(restaurant_name=restaurant_name),
            "main_request": template["request"].format(
                party_size=party_size,
                date=date,
                time=time
            ),
            "backup_options": "If that time isn't available, I'd be happy with any time between 6:00 PM and 8:30 PM.",
            "questions": template["questions"],
            "closing": template["closing"],
            "full_script": f"{template['greeting'].format(restaurant_name=restaurant_name)} {template['request'].format(party_size=party_size, date=date, time=time)}"
        }
        
        if special_requests:
            script["special_requests"] = f"I also have a special request: {special_requests}"
        
        return script

    def _extract_greeting(self, script_text: str) -> str:
        """Extract greeting from script text"""
        lines = script_text.split('\n')
        for line in lines:
            if any(word in line.lower() for word in ['hello', 'hi', 'good morning', 'good afternoon', 'good evening']):
                return line.strip()
        return "Hello, I'm calling to make a reservation."

    def _extract_main_request(self, script_text: str) -> str:
        """Extract main reservation request from script text"""
        lines = script_text.split('\n')
        for line in lines:
            if any(word in line.lower() for word in ['reservation', 'table', 'book', 'reserve']):
                return line.strip()
        return "I'd like to make a reservation."

    def _extract_backup_options(self, script_text: str) -> str:
        """Extract backup time options from script text"""
        lines = script_text.split('\n')
        for line in lines:
            if any(word in line.lower() for word in ['backup', 'alternative', 'other time', 'if not available']):
                return line.strip()
        return "If that time isn't available, I'm flexible with other times."

    def _extract_questions(self, script_text: str) -> List[str]:
        """Extract questions from script text"""
        questions = []
        lines = script_text.split('\n')
        for line in lines:
            if line.strip().endswith('?'):
                questions.append(line.strip())
        return questions if questions else ["Do you have any special requirements?"]

    def _extract_closing(self, script_text: str) -> str:
        """Extract closing from script text"""
        lines = script_text.split('\n')
        for line in reversed(lines):
            if any(word in line.lower() for word in ['thank you', 'thanks', 'appreciate', 'goodbye']):
                return line.strip()
        return "Thank you for your time."

    async def _simulate_call(self, restaurant_name: str, phone_number: str, script: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate a restaurant call (in production, this would use Twilio)"""
        
        # Simulate different call outcomes
        import random
        
        outcomes = [
            {
                "status": "success",
                "availability": True,
                "confirmed_time": "7:00 PM",
                "confirmation_number": f"CONF{random.randint(10000, 99999)}",
                "notes": "Reservation confirmed successfully",
                "duration": random.randint(2, 5)
            },
            {
                "status": "partial_success",
                "availability": True,
                "suggested_times": ["6:30 PM", "8:00 PM", "8:30 PM"],
                "notes": "Requested time not available, alternative times offered",
                "duration": random.randint(3, 6)
            },
            {
                "status": "no_availability",
                "availability": False,
                "notes": "No availability for requested date/time",
                "suggested_alternative_dates": ["Tomorrow", "Next Friday", "Next Saturday"],
                "duration": random.randint(2, 4)
            }
        ]
        
        # Simulate call duration and outcome
        await asyncio.sleep(1)  # Simulate call time
        
        outcome = random.choice(outcomes)
        
        # Add restaurant-specific responses
        if restaurant_name == "Bella Italia":
            outcome["restaurant_response"] = "Yes, we have availability. We'll need a credit card to hold the reservation."
        elif restaurant_name == "Trattoria Roma":
            outcome["restaurant_response"] = "We have a table available. Do you have any dietary restrictions?"
        else:
            outcome["restaurant_response"] = "Let me check our availability for you."
        
        return outcome

    async def schedule_call(
        self,
        restaurant_name: str,
        phone_number: str,
        scheduled_time: str,
        call_type: str = "reservation_check",
        **kwargs
    ) -> Dict[str, Any]:
        """Schedule a call for later"""
        
        return {
            "status": "scheduled",
            "restaurant": restaurant_name,
            "phone_number": phone_number,
            "scheduled_time": scheduled_time,
            "call_type": call_type,
            "call_id": f"CALL{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "timestamp": datetime.now().isoformat()
        }

    async def get_call_history(self, restaurant_name: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get call history"""
        
        # Mock call history
        history = [
            {
                "call_id": "CALL20231201120000",
                "restaurant": "Bella Italia",
                "phone_number": "(555) 123-4567",
                "date": "2023-12-01",
                "time": "12:00 PM",
                "status": "completed",
                "result": "Reservation confirmed for 7:00 PM"
            },
            {
                "call_id": "CALL20231130150000",
                "restaurant": "Trattoria Roma",
                "phone_number": "(555) 987-6543",
                "date": "2023-11-30",
                "time": "3:00 PM",
                "status": "completed",
                "result": "No availability, suggested alternative times"
            }
        ]
        
        if restaurant_name:
            history = [call for call in history if call["restaurant"] == restaurant_name]
        
        return history

    def get_restaurant_phone(self, restaurant_name: str) -> Optional[str]:
        """Get restaurant phone number"""
        return self.restaurant_phones.get(restaurant_name)

    async def validate_phone_number(self, phone_number: str) -> Dict[str, Any]:
        """Validate phone number format"""
        
        # Simple phone number validation
        phone_pattern = r'^\(?([0-9]{3})\)?[-. ]?([0-9]{3})[-. ]?([0-9]{4})$'
        match = re.match(phone_pattern, phone_number)
        
        if match:
            formatted_number = f"({match.group(1)}) {match.group(2)}-{match.group(3)}"
            return {
                "valid": True,
                "formatted": formatted_number,
                "country_code": "+1"  # Assuming US
            }
        else:
            return {
                "valid": False,
                "error": "Invalid phone number format"
            }

    async def generate_call_summary(self, call_result: Dict[str, Any]) -> str:
        """Generate a summary of the call using AI"""
        
        try:
            prompt = f"""
            Generate a brief, professional summary of this restaurant call:
            
            Restaurant: {call_result.get('restaurant', 'Unknown')}
            Status: {call_result.get('status', 'Unknown')}
            Notes: {call_result.get('notes', 'No notes')}
            Duration: {call_result.get('duration', 0)} minutes
            
            The summary should be 1-2 sentences and highlight the key outcome.
            """
            
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that creates concise call summaries."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            return f"Call to {call_result.get('restaurant', 'restaurant')}: {call_result.get('status', 'Unknown status')}"
