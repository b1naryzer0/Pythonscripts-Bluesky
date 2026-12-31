# Pythonscripts-Bluesky


### CreateModlistBasedOnWordSearch.py
A python script to manage a moderation listand fill it with accounts who posted a certain word (the example is based on a URL search)
The script logs into a given Bluesky client handle, searches for posts containing a specific URL (or search string), and adds unique authors to a moderation list while avoiding duplicates.
Good advice: please do NOT fill the TARGET_URL variable with trivial keywords; instead, enter a search string that is as specific as possible!
