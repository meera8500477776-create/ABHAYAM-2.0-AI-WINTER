import argparse
from booking import Booking, make_qr
p=argparse.ArgumentParser(description="Synthetic concert booking; no payment")
p.add_argument("--db",default="booking.sqlite")
sub=p.add_subparsers(dest="command",required=True)
sub.add_parser("seats")
book=sub.add_parser("book");book.add_argument("seat");book.add_argument("--qr",default="ticket.png")
for name in ("verify","redeem"):
    s=sub.add_parser(name);s.add_argument("token")
a=p.parse_args();db=Booking(a.db)
if a.command=="seats": print(db.seats())
elif a.command=="book":
    ticket=db.book(a.seat);make_qr(ticket["token"],a.qr);print(ticket)
elif a.command=="verify": print(db.verify(a.token))
else: print({"redeemed":db.redeem(a.token)})
