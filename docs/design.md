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

## Data model

- `services` stores the service name and duration. Knotless braids take
  300 minutes, and a wash and blow takes 60 minutes.
- `bookings` stores the customer's name, chosen service, start time,
  end time, and whether the appointment is confirmed or cancelled.

  ## Booking rules

- The salon has one stylist and opens Tuesday to Saturday, 09:00–18:00 SAST.
- Appointments start on the hour or half hour and must finish by closing time.
- The API rejects bookings in the past or bookings that overlap a confirmed appointment.
- Back-to-back bookings are allowed. If knotless braids end at 14:00,
  a wash and blow can start at 14:00 if the next hour is free.
- Rescheduling checks the new time for conflicts. Cancelling frees up the slot.

## Booking rules

- The salon has one stylist and opens Tuesday to Saturday, 09:00–18:00 SAST.
- Appointments start on the hour or half hour and must finish by closing time.
- The API rejects bookings in the past or bookings that overlap a confirmed appointment.
- Back-to-back bookings are allowed. If knotless braids end at 14:00,
  a wash and blow can start at 14:00 if the next hour is free.
- Rescheduling checks the new time for conflicts. Cancelling frees up the slot.
