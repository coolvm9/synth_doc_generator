"""
Synthetic data generation module
Handles all fake data creation using Faker
"""

import logging
from faker import Faker
import config

logger = logging.getLogger(__name__)

class SyntheticDataGenerator:
    def __init__(self, locale: str = None):
        self.locale = locale or config.FAKER_LOCALE
        self.fake = Faker(self.locale)
        logger.info(f"SyntheticDataGenerator initialized with locale: {self.locale}")
    
    def generate(self, data_type: str) -> str:
        """Generate synthetic data based on type"""
        logger.debug(f"Generating synthetic data for type: {data_type}")
        generators = {
            "ssn": lambda: self.fake.ssn(),
            "name": lambda: self.fake.name(),
            "first_name": lambda: self.fake.first_name(),
            "last_name": lambda: self.fake.last_name(),
            "address": lambda: self.fake.address(),
            "street_address": lambda: self.fake.street_address(),
            "city": lambda: self.fake.city(),
            "state": lambda: self.fake.state_abbr(),
            "zipcode": lambda: self.fake.zipcode(),
            "phone_number": lambda: self.fake.phone_number(),
            "email": lambda: self.fake.email(),
            "date": lambda: self.fake.date(),
            "birth_date": lambda: self.fake.date_of_birth().strftime("%m/%d/%Y"),
            "company": lambda: self.fake.company(),
            "job": lambda: self.fake.job(),
            "account_number": lambda: self.fake.bban(),
            "currency": lambda: f"${self.fake.random_number(digits=4)}.{self.fake.random_number(digits=2):02d}",
            "uuid4": lambda: str(self.fake.uuid4()),
            "license_plate": lambda: self.fake.license_plate(),
            "case_number": lambda: f"CASE-{self.fake.random_number(digits=8)}"
        }
        
        generator = generators.get(data_type, lambda: f"[{data_type.upper()}]")
        result = generator()
        logger.debug(f"Generated {data_type}: {result}")
        return result
    
    def generate_consistent_person(self) -> dict:
        """Generate a consistent set of personal data"""
        logger.info("Generating consistent person data")
        first_name = self.fake.first_name()
        last_name = self.fake.last_name()
        
        return {
            "first_name": first_name,
            "last_name": last_name,
            "name": f"{first_name} {last_name}",
            "email": f"{first_name.lower()}.{last_name.lower()}@{self.fake.domain_name()}",
            "phone_number": self.fake.phone_number(),
            "ssn": self.fake.ssn(),
            "birth_date": self.fake.date_of_birth().strftime("%m/%d/%Y"),
            "address": self.fake.address(),
            "street_address": self.fake.street_address(),
            "city": self.fake.city(),
            "state": self.fake.state_abbr(),
            "zipcode": self.fake.zipcode()
        }