# iOS App Development Prompt for SQMS

## Project Overview
Build an iOS mobile application for Al-Fayha College Smart Queue Management System that allows students to take tickets for different service departments.

## App Purpose
Students use this app to:
1. Select a service type (Registration, Finance, Academic Advising, General Inquiry)
2. Enter their name
3. Get a ticket number
4. Track their position in the queue
5. Receive estimated wait time

## API Integration
The app connects to FastAPI backend at: `http://localhost:8000` (change to production URL)

### Required API Endpoints:

1. **Get Service Types**
   - `GET /api/display/service-types`
   - Returns list of available services with descriptions

2. **Create Ticket**
   - `POST /api/tickets`
   - Body: `{"name": "string", "service_type": "string"}`
   - Returns: ticket number, queue position, estimated wait time

3. **Get Ticket Status**
   - `GET /api/tickets/{ticket_number}`
   - Returns: current status, position, wait time

4. **Get Queue Position**
   - `GET /api/tickets/{ticket_number}/position`
   - Returns: current position in queue

## App Screens

### 1. Welcome Screen
- App logo and title: "Al-Fayha College Queue System"
- "Get Ticket" button
- "Check My Ticket" button
- College branding colors

### 2. Service Selection Screen
- Display 4 service types as cards:
  - Registration (icon: 📝)
  - Finance (icon: 💰)
  - Academic Advising (icon: 🎓)
  - General Inquiry (icon: ℹ️)
- Each card shows:
  - Service name
  - Description
  - Number of available counters
  - Current wait time estimate
- Tap to select

### 3. Name Input Screen
- Text field for customer name
- Selected service type displayed
- "Get My Ticket" button
- Validation: name required (1-100 characters)

### 4. Ticket Display Screen (Main Screen)
- Large ticket number display
- Service type
- Current status badge (Waiting/Being Served/Completed)
- Queue position (e.g., "Position: 3 in queue")
- Estimated wait time (e.g., "~15 minutes")
- Arrival time
- "Refresh Status" button
- "Cancel Ticket" option
- Auto-refresh every 10 seconds

### 5. Ticket Lookup Screen
- Text field to enter ticket number
- "Find Ticket" button
- Shows same info as Ticket Display Screen

## Technical Requirements

### iOS Development:
- Swift 5.0+
- SwiftUI for UI
- iOS 15.0+ target
- URLSession for API calls
- Combine framework for reactive updates

### Features:
1. **Network Layer**
   - Create APIService class
   - Handle JSON encoding/decoding
   - Error handling with user-friendly messages
   - Loading states

2. **Data Models**
   ```swift
   struct ServiceType: Codable {
       let serviceType: String
       let description: String
       let availableCounters: Int
   }
   
   struct Ticket: Codable {
       let ticketNumber: Int
       let name: String
       let serviceType: String
       let estimatedWaitMinutes: Int
       let queuePosition: Int
       let arrivalTime: Date
       let status: String
   }
   
   struct TicketPosition: Codable {
       let ticketNumber: Int
       let position: Int
       let estimatedWaitMinutes: Int
       let status: String
   }
   ```

3. **Auto-Refresh**
   - Timer to refresh ticket status every 10 seconds
   - Pull-to-refresh gesture
   - Show last updated timestamp

4. **Local Storage**
   - Save last ticket number in UserDefaults
   - Quick access to recent ticket

5. **UI/UX**
   - Clean, modern design
   - Large, readable fonts for ticket numbers
   - Color-coded status badges:
     - Waiting: Orange
     - Being Served: Green
     - Completed: Blue
     - Cancelled: Red
   - Haptic feedback on ticket generation
   - Success/error animations

6. **Error Handling**
   - Network connectivity check
   - Graceful error messages
   - Retry mechanism
   - Offline mode message

## Design Guidelines

### Colors:
- Primary: #3498db (Blue)
- Success: #2ecc71 (Green)
- Warning: #f39c12 (Orange)
- Danger: #e74c3c (Red)
- Background: #f8f9fa (Light Gray)
- Text: #2c3e50 (Dark Gray)

### Typography:
- Ticket Number: 72pt, Bold
- Headers: 24pt, Semibold
- Body: 16pt, Regular
- Captions: 14pt, Regular

### Spacing:
- Use consistent 16pt padding
- 24pt spacing between sections
- 8pt spacing between related elements

## Example API Calls in Swift

```swift
class APIService {
    static let shared = APIService()
    private let baseURL = "http://localhost:8000"
    
    func getServiceTypes() async throws -> [ServiceType] {
        let url = URL(string: "\(baseURL)/api/display/service-types")!
        let (data, _) = try await URLSession.shared.data(from: url)
        return try JSONDecoder().decode([ServiceType].self, from: data)
    }
    
    func createTicket(name: String, serviceType: String) async throws -> Ticket {
        let url = URL(string: "\(baseURL)/api/tickets")!
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        
        let body = ["name": name, "service_type": serviceType]
        request.httpBody = try JSONEncoder().encode(body)
        
        let (data, _) = try await URLSession.shared.data(for: request)
        return try JSONDecoder().decode(Ticket.self, from: data)
    }
    
    func getTicketStatus(ticketNumber: Int) async throws -> Ticket {
        let url = URL(string: "\(baseURL)/api/tickets/\(ticketNumber)")!
        let (data, _) = try await URLSession.shared.data(from: url)
        return try JSONDecoder().decode(Ticket.self, from: data)
    }
}
```

## Deliverables

1. Complete iOS app with all screens
2. Network layer with API integration
3. SwiftUI views for all screens
4. Data models matching API responses
5. Error handling and loading states
6. App icon and launch screen
7. README with setup instructions

## Testing Checklist

- [ ] Can select service type
- [ ] Can enter name and create ticket
- [ ] Ticket number displays correctly
- [ ] Status updates automatically
- [ ] Can look up existing ticket
- [ ] Error messages show for network issues
- [ ] App handles API errors gracefully
- [ ] UI is responsive and smooth
- [ ] Works on different iPhone sizes
- [ ] Dark mode support (optional)

## Future Enhancements (Optional)

1. Push notifications when ticket is called
2. QR code for ticket
3. Arabic language support
4. Share ticket via SMS/WhatsApp
5. Map showing counter locations
6. Feedback/rating system after service

## Notes

- Use async/await for API calls
- Implement proper error handling
- Add loading indicators
- Test with different network conditions
- Ensure accessibility support
- Follow iOS Human Interface Guidelines
