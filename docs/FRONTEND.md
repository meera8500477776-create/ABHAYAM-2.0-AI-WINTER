# Frontend specification
React, TypeScript, Vite, Tailwind. Spacious winter hero, decorative snowfall with reduced-motion support, accessible navigation and separate routes.

## Required routes
- / — landing
- /join-event — QR or code
- /dashboard — attendee overview
- /captions — live transcription
- /sound-radar — environmental sound classification
- /communication — two-way communication
- /festive — visual music and countdown
- /assistant — Bedrock/Strands agent
- /safety — alerts and assistance
- /gestures — limited gesture shortcuts
- /organiser — protected event management
- /settings — accessibility preferences
- /events — concert discovery
- /events/:id — concert details
- /events/:id/seats — interactive seating and price totals
- /checkout — simulated booking confirmation
- /tickets — digital tickets and QR codes

Booking must use server-side prices, atomic seat reservations, expiration and duplicate-booking protection. No real payments or actual concert inventory without authorized integration. QR tickets link to event rooms; use signed or opaque tokens. Accessible seats and captions must be accurately described. Keyboard-operable seat grid, text labels, no color-only indicators, no flashing. All 17 routes planned; none implemented yet.
