from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from .models import Space, Testimonial

class TrustBeaconTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        # Create standard test user
        self.user = User.objects.create_user(username='testuser', email='test@example.com', password='password123')
        
    def test_user_profile_creation_signal(self):
        """Test that Profile is automatically created on User creation"""
        self.assertIsNotNone(self.user.profile)
        self.assertEqual(self.user.profile.subscription_status, 'free')

    def test_space_creation_and_slug(self):
        """Test space creation and slug auto-generation"""
        self.client.login(username='testuser', password='password123')
        
        # Create first space
        space = Space.objects.create(
            user=self.user,
            name="My Product Space",
            title="Laissez un avis",
            custom_message="Merci !"
        )
        self.assertEqual(space.slug, "my-product-space")
        
        # Create duplicate name to test slug collision handling
        space2 = Space.objects.create(
            user=self.user,
            name="My Product Space",
        )
        self.assertEqual(space2.slug, "my-product-space-1")

    def test_testimonial_submission(self):
        """Test public testimonial submission"""
        space = Space.objects.create(
            user=self.user,
            name="Test Space"
        )
        
        url = reverse('submit_testimonial', args=[space.slug])
        response = self.client.post(url, {
            'client_name': "Alice Smith",
            'client_email': "alice@example.com",
            'client_title_role': "CEO at Acme",
            'rating': 4,
            'content': "Great product! Highly recommend."
        })
        
        self.assertEqual(response.status_code, 200)
        # Check database entry
        self.assertEqual(Testimonial.objects.count(), 1)
        testimonial = Testimonial.objects.first()
        self.assertEqual(testimonial.client_name, "Alice Smith")
        self.assertEqual(testimonial.rating, 4)
        self.assertEqual(testimonial.is_approved, False) # Should be pending by default

    def test_free_plan_limits(self):
        """Test that free plan users are restricted to 1 space"""
        self.client.login(username='testuser', password='password123')
        
        # Create first space
        Space.objects.create(user=self.user, name="First Space")
        
        # Try to view dashboard and verify can_create_space is False
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.context['can_create_space'], False)
        
        # Try to submit the form to create a second space - should redirect to pricing in real view, 
        # let's test view behavior by posting to space_create
        response = self.client.post(reverse('space_create'), {
            'name': "Second Space",
            'title': "Avis",
            'custom_message': "Msg",
            'accent_color': "#6366f1"
        })
        # Should redirect to pricing page since limit is reached
        self.assertRedirects(response, reverse('pricing'))
        self.assertEqual(Space.objects.count(), 1) # Still only 1 space

    def test_pro_plan_unlocks_unlimited_spaces(self):
        """Test that upgrade to Pro plan unlocks space creation"""
        # Upgrade profile to pro
        self.user.profile.subscription_status = 'pro'
        self.user.profile.save()
        
        self.client.login(username='testuser', password='password123')
        
        # Create two spaces
        Space.objects.create(user=self.user, name="First Space")
        Space.objects.create(user=self.user, name="Second Space")
        
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.context['can_create_space'], True)
        self.assertEqual(Space.objects.count(), 2)

    def test_checkout_simulation(self):
        """Test Stripe Mock Checkout process"""
        self.client.login(username='testuser', password='password123')
        self.assertEqual(self.user.profile.subscription_status, 'free')
        
        # Call post request to simulate charge confirmation
        response = self.client.post(reverse('checkout'))
        
        # Refresh user profile
        self.user.profile.refresh_from_db()
        self.assertEqual(self.user.profile.subscription_status, 'pro')
        self.assertRedirects(response, reverse('dashboard'))
