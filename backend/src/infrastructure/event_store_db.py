"""EventStoreDB (HTTP) repository for domain events."""
import json
import base64
from uuid import UUID, uuid4
from typing import List
import aiohttp
from pydantic import BaseModel


class EventStoreDBRepository:
    """EventStore DB (HTTP) repository for saving domain events to EventStoreDB."""
    
    def __init__(self, host: str = "localhost", port: int = 2113):
        """Initialize EventStore repository."""
        self.host = host
        self.port = port
        self.base_url = f"http://{host}:{port}"
        self.stream_prefix = "company-"
    
    def _get_stream_name(self, aggregate_id: UUID) -> str:
        """Get stream name for aggregate."""
        return f"{self.stream_prefix}{str(aggregate_id)}"
    
    def _serialize_event(self, event: object) -> dict:
        """Serialize domain event to dict using Pydantic serialization."""
        if not isinstance(event, BaseModel):
            raise ValueError(f"Event must be a Pydantic BaseModel, got {type(event).__name__}")
        
        # Use Pydantic's built-in JSON serialization (converts UUID to string, etc.)
        if hasattr(event, 'model_dump'):
            event_data = event.model_dump(mode='json')
        else:
            event_data = event.dict()
        event_type = event.__class__.__name__
        return {
            "type": event_type,
            "data": event_data
        }
    
    async def save_events(
        self,
        aggregate_id: UUID,
        events: List[object]
    ) -> None:
        """Save events to EventStore."""
        if not events:
            return
        
        stream_name = self._get_stream_name(aggregate_id)
        
        event_list = []
        for event in events:
            serialized = self._serialize_event(event)
            event_id = str(uuid4())
            data_json = json.dumps(serialized["data"])
            data_base64 = base64.b64encode(data_json.encode()).decode()
            metadata_base64 = base64.b64encode(b"{}").decode()
            
            event_list.append({
                "eventId": event_id,
                "eventType": serialized["type"],
                "data": data_base64,
                "metadata": metadata_base64
            })
        
        async with aiohttp.ClientSession() as session:
            url = f"{self.base_url}/streams/{stream_name}"
            headers = {
                "Content-Type": "application/vnd.eventstore.events+json",
                "ES-ExpectedVersion": "-2"  # -2 means "any" for appending
            }
            
            payload = json.dumps(event_list)
            
            async with session.post(url, data=payload.encode('utf-8'), headers=headers) as response:
                if response.status not in (201, 200):
                    error_text = await response.text()
                    try:
                        error_json = await response.json()
                        error_details = json.dumps(error_json, indent=2)
                    except:
                        error_details = error_text
                    raise Exception(f"Failed to save events: {response.status} - {error_details}")
    
    async def get_events(self, aggregate_id: UUID) -> List[dict]:
        """Get all events for an aggregate from EventStore."""
        stream_name = self._get_stream_name(aggregate_id)
        
        async with aiohttp.ClientSession() as session:
            # EventStore returns events in forward direction
            url = f"{self.base_url}/streams/{stream_name}/0/forward/100"
            headers = {
                "Accept": "application/vnd.eventstore.atom+json"
            }
            
            async with session.get(url, headers=headers) as response:
                if response.status == 404:
                    return []  # Stream doesn't exist yet
                if response.status not in (200, 201):
                    error_text = await response.text()
                    raise Exception(f"Failed to get events: {response.status} - {error_text}")
                
                data = await response.json()
                events = []
                
                # Parse EventStore Atom feed response
                entries = data.get("entries", [])
                for entry in entries:
                    event_type = entry.get("eventType", "")
                    # Decode base64 data
                    data_base64 = entry.get("data", "")
                    if data_base64:
                        try:
                            data_json = base64.b64decode(data_base64).decode()
                            event_data = json.loads(data_json)
                            events.append({
                                "type": event_type,
                                "data": event_data
                            })
                        except (ValueError, json.JSONDecodeError) as e:
                            # Skip invalid events
                            continue
        
        return events

