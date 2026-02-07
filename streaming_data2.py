import random
import time
import threading
import json
from azure.iot.device import IoTHubDeviceClient, Message

# Generate connection strings for 500 devices
device_connection_strings = {
    f"M{i}": f"HostName=your-iothub.azure-devices.net;DeviceId=M{i};SharedAccessKey=ABC123XYZ{str(i).zfill(3)}" 
    for i in range(1, 501)
}

# Function to simulate abnormal data
def simulate_abnormal_data():
    abnormal_type = random.choice([None, 'high_voltage', 'high_current', 'energy_spike', 'late_arrival', 'duplicate'])
    
    if abnormal_type == 'high_voltage':
        voltage = random.choice([300, 350, 400])  # Unusually high voltage
        return {'voltage': voltage, 'current': None, 'energy_kwh': None, 'event_ts': None}
    elif abnormal_type == 'high_current':
        current = random.uniform(50.0, 100.0)  # Unusually high current
        return {'voltage': None, 'current': current, 'energy_kwh': None, 'event_ts': None}
    elif abnormal_type == 'energy_spike':
        energy_consumed = random.uniform(500.0, 1000.0)  # Very high energy spike
        return {'voltage': None, 'current': None, 'energy_kwh': energy_consumed, 'event_ts': None}
    elif abnormal_type == 'late_arrival':
        event_ts = time.strftime('%Y-%m-%dT%H:%M:%S', time.gmtime(time.time() - random.randint(3600, 86400)))  # Simulate late data
        return {'voltage': None, 'current': None, 'energy_kwh': None, 'event_ts': event_ts}
    elif abnormal_type == 'duplicate':
        return {'voltage': None, 'current': None, 'energy_kwh': None, 'event_ts': None, 'duplicate': True}
    else:
        return None  # No abnormality


# Function to simulate data for each device
def send_data(meter_id, connection_string):
    client = IoTHubDeviceClient.create_from_connection_string(connection_string)
    
    last_sent_data = None
    while True:
        # Random delay between 30 to 120 seconds for each device
        delay = random.randint(30, 120)  # Adjust as per your need
        print(f"Device {meter_id} will wait {delay} seconds before sending next data.")
        
        # Normal data generation
        energy_consumed = random.uniform(0.1, 120.0)  # kWh
        voltage = random.choice([210, 220, 230, 260])  # Voltage levels
        current = random.uniform(5.0, 30.0)  # Amps
        region = random.choice(['North', 'South', 'West'])
        meter_type = random.choice(['Residential', 'Commercial', 'Industrial'])
        event_ts = time.strftime('%Y-%m-%dT%H:%M:%S', time.gmtime(time.time()))  # Current time in ISO format

        # Simulate abnormal behavior for 5% of devices
        abnormal_data = None
        if random.random() < 0.05:  # 5% chance of abnormal data
            abnormal_data = simulate_abnormal_data()

        if abnormal_data == {'duplicate': True} and last_sent_data is not None:
            # Simulate duplicate data
            data = last_sent_data
        elif abnormal_data:
            # Apply abnormal data
            data = {
                "meter_id": meter_id,
                "event_ts": event_ts if abnormal_data['event_ts'] is None else abnormal_data['event_ts'],
                "energy_kwh": abnormal_data.get('energy_kwh', energy_consumed),
                "voltage": abnormal_data.get('voltage', voltage),
                "current": abnormal_data.get('current', current),
                "region": region,
                "meter_type": meter_type
            }
        else:
            # Regular data without abnormalities
            data = {
                "meter_id": meter_id,
                "event_ts": event_ts,
                "energy_kwh": energy_consumed,
                "voltage": voltage,
                "current": current,
                "region": region,
                "meter_type": meter_type
            }

        # Send the message to IoT Hub
        msg = Message(json.dumps(data))  # Convert dictionary to JSON string
        client.send_message(msg)
        print(f"Device {meter_id} sent data: {data}")
        
        # Save the last sent data in case it is a duplicate
        last_sent_data = data
        
        # Wait for the randomized delay before sending next data
        time.sleep(delay)  # This is the customized delay for each device

# Main logic
if __name__ == "__main__":
    # Start threads for all devices using the connection strings
    threads = []
    for meter_id, connection_string in device_connection_strings.items():
        thread = threading.Thread(target=send_data, args=(meter_id, connection_string))
        threads.append(thread)
        thread.start()

    # Wait for all threads to finish
    for thread in threads:
        thread.join()
