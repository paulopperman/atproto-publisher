from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse
from django.template import loader
from atproto import Client

from atproto_publisher.settings import PUBLIC_API
from publisher.models import PagePost

def get_next_post(thread):
	if thread.post.reply_count > 0:
		if thread.replies is not None:
			for reply in thread.replies:
				if reply.post.author == thread.post.author:
					return reply
				else:
					return None
		else:
			client = Client(PUBLIC_API)
			threadresponse = client.get_post_thread(thread.post.uri)
			next_post = get_next_post(threadresponse.thread)
			return next_post
	else:
		return None

def extract_thread(threadresponse, post_list=None):
	if post_list is None:
		post_list = []

	thread = threadresponse.thread
	if thread.post.record.reply is not None:
		root_uri = thread.post.record.reply.root.uri
	else:
		root_uri = thread.post.uri
		post_list.append(thread.post)
	author = thread.post.author

	next_post = get_next_post(thread)
	while next_post is not None:
		post_list.append(next_post.post)
		next_post = get_next_post(next_post)

	return post_list

# Create your views here.
def index(request):
	latest_posts = PagePost.objects.order_by('-id')[:5]
	template = loader.get_template("publisher/index.html")
	context = {'latest_posts': latest_posts}
	return HttpResponse(template.render(context, request))

def view_page(request, post_id):
	page = get_object_or_404(PagePost, pk=post_id)
	client = Client(PUBLIC_API)
	#thread_response = client.app.bsky.feed.get_post_thread(params={"uri":page.post_thread_aturi,"depth":1000}) # force depth until find a better way
	thread_response = client.get_post_thread(uri=page.post_thread_aturi, depth=1000)
	# thread_list = []
	# root_post = thread_response.thread.post
	poster = thread_response.thread.post.author
	# thread_list.append(root_post)
	# # drill down recursively
	# next_post = get_next_post_in_thread(thread_response.thread, poster)
	# while next_post is not None:
	# 	thread_list.append(next_post.post)
	# 	next_post = get_next_post_in_thread(next_post, poster)
	thread_list = extract_thread(thread_response)
	#TODO: lots of work to do with facets.  Do here or in front end?
	return render(request, "publisher/thread_post.html", {'page': page, 'author':poster, 'thread': thread_list})