from pydantic import BaseModel

class Address(BaseModel):
    city: str
    state: str
    pin: str

class Patient(BaseModel):

    name: str
    age: int
    gender: str
    address: Address

address_dict = {'city': 'Bengaluru', 'state': 'Karnataka', 'pin': '560068'}

address1 = Address(**address_dict)

patient_dict = {'name': 'Soumadiptya Chakraborty', 'age': 36, 'gender': 'M', 'address': address1}

patient_1 = Patient(**patient_dict)

print(f"Patient details: {patient_1.name, patient_1.age, patient_1.address}")