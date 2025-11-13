from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse
from django.template import loader
from atproto import Client

from atproto_publisher.settings import PUBLIC_API
from publisher.models import PagePost

def get_next_post_in_thread(threaded_post, poster):
	if len(threaded_post.replies) > 0:
		for reply in threaded_post.replies:
			if reply.post.author == poster:
				return reply
	return None

# Create your views here.
def index(request):
	latest_posts = PagePost.objects.order_by('-id')[:5]
	template = loader.get_template("publisher/index.html")
	context = {'latest_posts': latest_posts}
	return HttpResponse(template.render(context, request))

def view_page(request, post_id):
	page = get_object_or_404(PagePost, pk=post_id)
	client = Client(PUBLIC_API)
	thread_response = client.app.bsky.feed.get_post_thread(params={"uri":page.post_thread_aturi,"depth":1000}) # force depth until find a better way
	thread_list = []
	root_post = thread_response.thread.post
	poster = root_post.author
	thread_list.append(root_post)
	# drill down recursively
	next_post = get_next_post_in_thread(thread_response.thread, poster)
	while next_post is not None:
		thread_list.append(next_post.post)
		next_post = get_next_post_in_thread(next_post, poster)
	#TODO: lots of work to do with facets.  Do here or in front end?
	return render(request, "publisher/thread_post.html", {'page': page, 'author':poster, 'thread': thread_list})