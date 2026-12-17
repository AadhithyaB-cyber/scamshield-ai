"""Synthetic Indian-context SMS, generated from templates. Not real messages."""
import random

SCAM = [
 "Dear customer your {bank} account will be blocked today. Update KYC at http://{bank}-kyc.xyz",
 "Your {bank} netbanking is suspended. Verify PAN now http://secure-{bank}.top",
 "Share the OTP to get your refund of Rs {amt} credited instantly",
 "You have received Rs {amt} cashback. Enter your UPI PIN to accept the payment",
 "Electricity power will be disconnected tonight. Call officer {phone} immediately",
 "Work from home, earn Rs {amt} daily by liking videos. WhatsApp {phone}",
 "Pre-approved loan of Rs {amt} without documents. Pay processing fee to release",
 "Your parcel is held at customs. Pay Rs {amt} now at http://indiapost-track.top",
 "Congratulations! You won Rs {amt} in KBC lottery. Contact manager {phone}",
 "Your SIM will be deactivated in 24 hours. Complete e-KYC by calling {phone}",
 "Income tax refund of Rs {amt} approved. Submit account details at http://itr-refund.xyz",
 "FASTag KYC expired. Update now to avoid Rs {amt} penalty http://fastag-update.top",
 "I sent Rs {amt} to you by mistake. Please scan this QR code and return it",
 "Your {bank} reward points worth Rs {amt} expire today. Redeem http://{bank}-rewards.xyz",
 "Part time job selected. Pay registration Rs {amt} to confirm your joining",
 "Police case registered on your Aadhaar. You are under digital arrest, call {phone}",
]
LEGIT = [
 "{otp} is your OTP for {bank} login. Do not share it with anyone",
 "Rs {amt} debited from your {bank} a/c XX{last} on 12-Nov. Not you? Call the number on your card",
 "Rs {amt} credited to your {bank} a/c XX{last} via UPI. Ref {otp}",
 "Your train PNR {otp} is confirmed. Coach B2 seat 34. Happy journey",
 "Your cab is arriving in 4 minutes. Share start code {last} with the driver",
 "Your order has been shipped and will be delivered by Friday",
 "{bank} will never ask for your OTP, PIN or password. Stay alert",
 "Your electricity bill of Rs {amt} is generated. Due date 25th. Pay on the official app",
 "Your KYC update at {bank} is complete. No further action is needed",
 "Appointment confirmed for tomorrow at 10 am. Please carry your previous reports",
 "Your recharge of Rs {amt} is successful. Validity 28 days",
 "Use {otp} to verify your UPI registration. {bank} never calls to ask for this code",
 "Your salary for November has been credited to your {bank} account",
 "College will remain closed tomorrow due to heavy rain. Classes move online",
 "Your food order is out for delivery. Give OTP {last} to the rider at your door",
 "EMI of Rs {amt} for loan XX{last} will be auto-debited on the 5th",
]


def _fill(t, r):
    return t.format(bank=r.choice(["SBI", "HDFC", "ICICI", "Axis", "Canara"]),
                    amt=r.choice([499, 999, 1499, 4999, 9850, 25000]),
                    phone=f"9{r.randint(10**8, 10**9-1)}", otp=r.randint(100000, 999999),
                    last=r.randint(1000, 9999))


def make(fold=None, per_template=25, seed=7):
    """Return (train, test). fold 0-3 holds out every 4th template; fold=None trains on all."""
    r = random.Random(seed)
    train, test = [], []
    for label, templates in ((1, SCAM), (0, LEGIT)):
        for i, t in enumerate(templates):
            out = test if fold is not None and i % 4 == fold else train
            out += [(_fill(t, r), label) for _ in range(per_template)]
    return train, test
