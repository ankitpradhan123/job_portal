class LocationType:
    REMOTE = 'remote'
    ONSITE = 'onsite'
    HYBRID = 'hybrid'
    CHOICES = [
        (REMOTE, 'Remote'),
        (ONSITE, 'On-site'),
        (HYBRID, 'Hybrid'),
    ]


class EmploymentType:
    FULL_TIME = 'full_time'
    PART_TIME = 'part_time'
    CONTRACT = 'contract'
    INTERNSHIP = 'internship'
    CHOICES = [
        (FULL_TIME, 'Full Time'),
        (PART_TIME, 'Part Time'),
        (CONTRACT, 'Contract'),
        (INTERNSHIP, 'Internship'),
    ]


class ExperienceLevel:
    ENTRY = 'entry'
    MID = 'mid'
    SENIOR = 'senior'
    LEAD = 'lead'
    EXECUTIVE = 'executive'
    CHOICES = [
        (ENTRY, 'Entry'),
        (MID, 'Mid'),
        (SENIOR, 'Senior'),
        (LEAD, 'Lead'),
        (EXECUTIVE, 'Executive'),
    ]


class SubscriptionStatus:
    ACTIVE = 'active'
    EXPIRED = 'expired'
    CANCELLED = 'cancelled'
    PAST_DUE = 'past_due'
    TRIALING = 'trialing'
    CHOICES = [
        (ACTIVE, 'Active'),
        (EXPIRED, 'Expired'),
        (CANCELLED, 'Cancelled'),
        (PAST_DUE, 'Past Due'),
        (TRIALING, 'Trialing'),
    ]


class OrderStatus:
    CREATED = 'created'
    PAID = 'paid'
    FAILED = 'failed'
    CHOICES = [
        (CREATED, 'Created'),
        (PAID, 'Paid'),
        (FAILED, 'Failed'),
    ]


class PaymentStatus:
    SUCCESS = 'success'
    FAILED = 'failed'
    CHOICES = [
        (SUCCESS, 'Success'),
        (FAILED, 'Failed'),
    ]


class PaymentGateway:
    RAZORPAY = 'razorpay'
    CHOICES = [
        (RAZORPAY, 'Razorpay'),
    ]


class ApplicationStatus:
    INTERESTED = 'interested'
    APPLIED = 'applied'
    INTERVIEWING = 'interviewing'
    OFFERED = 'offered'
    REJECTED = 'rejected'
    CHOICES = [
        (INTERESTED, 'Interested'),
        (APPLIED, 'Applied'),
        (INTERVIEWING, 'Interviewing'),
        (OFFERED, 'Offered'),
        (REJECTED, 'Rejected'),
    ]


class ScraperRunStatus:
    RUNNING = 'running'
    SUCCESS = 'success'
    FAILED = 'failed'
    PARTIAL = 'partial'
    CHOICES = [
        (RUNNING, 'Running'),
        (SUCCESS, 'Success'),
        (FAILED, 'Failed'),
        (PARTIAL, 'Partial'),
    ]


class CompanySize:
    STARTUP = 'startup'
    SMALL = 'small'
    MEDIUM = 'medium'
    LARGE = 'large'
    ENTERPRISE = 'enterprise'
    CHOICES = [
        (STARTUP, 'Startup'),
        (SMALL, 'Small'),
        (MEDIUM, 'Medium'),
        (LARGE, 'Large'),
        (ENTERPRISE, 'Enterprise'),
    ]
