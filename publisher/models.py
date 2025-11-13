from django.core.validators import URLValidator
from django.db import models
from urllib.parse import urlparse
from atproto import Client
from atproto_publisher.settings import PUBLIC_API

aturi_validator = URLValidator(schemes=['at'])

# Create your models here.
class PagePost(models.Model):
	title = models.CharField(max_length=200)
	#post_thread_aturi = models.URLField(validators=[aturi_validator]) #TODO validator doesn't work on valit aturi
	post_thread_aturi = models.TextField()
	#TODO consider caching an atproto post_thread object in the database
	#TODO add an exception handler in __init__ to catch http urls and convert to aturis

	def convert_bsky_url(self, bsky_url):
		client = Client(PUBLIC_API)
		url_data = urlparse(bsky_url)
		if url_data.netloc == 'bsky.app':
			path = url_data.path.split('/')
			user = client.get_profile(path[2])
			post = path[4]
			aturi = 'at://%s/app.bsky.feed.post/%s' % (user.did, post)
			self.post_thread_aturi = aturi
			self.save(update_fields=['post_thread_aturi']) #TODO check the save order of operations here
			return aturi
		else: return bsky_url