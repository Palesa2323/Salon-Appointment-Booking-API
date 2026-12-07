# Salon Booking API Design

The API manages appointments for a Johannesburg hair salon with one stylist.
Customers can browse services and available times, book an appointment,
reschedule, or cancel. The salon can view bookings by date.

## API endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/services` | List services and their durations |
| GET | `/slots?date=YYYY-MM-DD&service_id=1` | List available start times for a service on a given date |
| POST | `/bookings` | Create an appointment |
| GET | `/bookings?date=YYYY-MM-DD` | List appointments for a given date |
| PATCH | `/bookings/{booking_id}` | Reschedule an appointment |
| DELETE | `/bookings/{booking_id}` | Cancel an appointment |