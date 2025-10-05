# HR-Xen Landing Backend

Django REST Framework backend for the HR-Xen landing page with dynamic content management for Pricing, Support, and Blog sections.

## Features

### Pricing Module

- Dynamic pricing plans management
- Plan features and add-ons
- FAQ management
- Real-time pricing updates

### Support Module

- Support ticket system
- Knowledge base articles
- Contact form handling
- Email notifications
- Ticket assignment and tracking

### Blog Module

- Dynamic blog post management
- Categories and tags
- Comment system
- Newsletter subscriptions
- SEO optimization
- Analytics tracking

## Setup Instructions

### 1. Prerequisites

- Python 3.8+
- pip
- virtualenv (recommended)

### 2. Installation

```bash
# Clone the repository
git clone <repository-url>
cd hr_xen_landing_backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Environment Configuration

```bash
# Copy environment file
cp env.example .env

# Edit .env file with your settings
# At minimum, set SECRET_KEY and DEBUG
```

### 4. Database Setup

```bash
# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser
```

### 5. Load Sample Data (Optional)

```bash
# Create sample data for testing
python manage.py loaddata sample_data.json
```

### 6. Run Development Server

```bash
python manage.py runserver
```

The API will be available at `http://localhost:8000/api/v1/`

## API Endpoints

### Pricing

- `GET /api/v1/pricing/plans/` - List all pricing plans
- `GET /api/v1/pricing/plans/{id}/` - Get specific plan
- `GET /api/v1/pricing/plans/summary/` - Get all pricing data
- `GET /api/v1/pricing/addons/` - List add-ons
- `GET /api/v1/pricing/faqs/` - List FAQs

### Support

- `GET /api/v1/support/tickets/` - List support tickets
- `POST /api/v1/support/tickets/` - Create new ticket
- `GET /api/v1/support/tickets/{id}/` - Get specific ticket
- `POST /api/v1/support/tickets/{id}/add_comment/` - Add comment
- `GET /api/v1/support/articles/` - List knowledge base articles
- `POST /api/v1/support/messages/` - Submit contact form

### Blog

- `GET /api/v1/blog/posts/` - List blog posts
- `GET /api/v1/blog/posts/{slug}/` - Get specific post
- `GET /api/v1/blog/posts/featured/` - Get featured posts
- `GET /api/v1/blog/posts/popular/` - Get popular posts
- `GET /api/v1/blog/categories/` - List categories
- `GET /api/v1/blog/tags/` - List tags
- `POST /api/v1/blog/comments/` - Add comment
- `POST /api/v1/blog/subscriptions/` - Subscribe to newsletter

## Admin Interface

Access the Django admin at `http://localhost:8000/admin/` to manage:

- Pricing plans and features
- Support tickets and articles
- Blog posts and comments
- User management

## Frontend Integration

The backend is designed to work with the React frontend. Update your frontend API calls to point to the backend endpoints.

### Example Frontend Integration

```javascript
// API base URL
const API_BASE_URL = "http://localhost:8000/api/v1";

// Fetch pricing data
const fetchPricingData = async () => {
  const response = await fetch(`${API_BASE_URL}/pricing/plans/summary/`);
  return response.json();
};

// Create support ticket
const createSupportTicket = async (ticketData) => {
  const response = await fetch(`${API_BASE_URL}/support/tickets/`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(ticketData),
  });
  return response.json();
};
```

## Production Deployment

### 1. Environment Variables

Set the following environment variables in production:

- `SECRET_KEY`
- `DEBUG=False`
- `ALLOWED_HOSTS`
- `DATABASE_URL` (for PostgreSQL)
- `EMAIL_*` settings
- `CELERY_*` settings

### 2. Database

Use PostgreSQL in production:

```bash
pip install psycopg2-binary
```

### 3. Static Files

```bash
python manage.py collectstatic
```

### 4. Media Files

Configure AWS S3 or similar for media file storage.

## Testing

```bash
# Run tests
python manage.py test

# Run with coverage
pip install coverage
coverage run --source='.' manage.py test
coverage report
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is licensed under the MIT License.



