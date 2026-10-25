#!/usr/bin/env node
'use strict';

/*
 * Recent-posts feed for "Latest from Twitter" (twitter.mode: "recent").
 *
 * Calls GET https://api.x.com/2/users/:id/tweets and writes feed.json.
 * Does nothing unless both are set:
 *   - environment variable X_BEARER_TOKEN (a repository secret, never a file)
 *   - twitter.userId in site.config.json (digits only; spaces.userId is used if blank)
 * API errors are logged, feed.json is left as it was, and the script exits 0.
 * Requires Node 18+.
 */

const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');

function readJson(file) {
  return JSON.parse(fs.readFileSync(file, 'utf8').replace(/^\uFEFF/, ''));
}

function userIdFrom(config) {
  const t = config && config.twitter ? config.twitter : {};
  const s = config && config.spaces ? config.spaces : {};
  const id = String(t.userId || s.userId || '').trim();
  return /^\d{1,25}$/.test(id) ? id : '';
}

function handleFrom(config) {
  const h = String(config && config.twitter && config.twitter.handle || '').replace(/^@/, '').trim();
  return /^[A-Za-z0-9_]{1,15}$/.test(h) ? h : '';
}

function cleanText(value) {
  return String(value || '').replace(/[\u0000-\u0008\u000B-\u001F\u007F]/g, ' ').trim().slice(0, 600);
}

function feedFromApi(body, handle, nowIso, max) {
  const list = body && Array.isArray(body.data) ? body.data : [];
  const posts = [];
  for (const post of list) {
    if (posts.length >= max) break;
    const id = String(post && post.id || '');
    if (!/^\d{5,25}$/.test(id)) continue;
    posts.push({ id: id, text: cleanText(post.text), created_at: Date.parse(post.created_at || '') > 0 ? post.created_at : '' });
  }
  return { updated: nowIso, handle: handle, posts: posts };
}

async function main(env, opts) {
  const o = opts || {};
  const root = o.root || ROOT;
  const log = o.log || console.log;
  const fetchFn = o.fetch || globalThis.fetch;
  const token = String(env.X_BEARER_TOKEN || '').trim();
  const config = readJson(path.join(root, 'site.config.json'));
  const userId = userIdFrom(config);
  if (!token || !userId) {
    log('Skipping feed: set the X_BEARER_TOKEN secret and twitter.userId (or spaces.userId) to turn it on.');
    return { wrote: false };
  }
  const max = Math.max(1, Math.min(Number(config.twitter && config.twitter.maxPosts) || 5, 20));
  const url = new URL('https://api.x.com/2/users/' + userId + '/tweets');
  url.searchParams.set('max_results', String(Math.max(5, max)));
  url.searchParams.set('exclude', 'replies,retweets');
  url.searchParams.set('tweet.fields', 'created_at');
  let body;
  try {
    const res = await fetchFn(url.href, { headers: { Authorization: 'Bearer ' + token } });
    if (!res.ok) {
      log('Twitter API returned ' + res.status + '. feed.json left unchanged.');
      return { wrote: false };
    }
    body = await res.json();
  } catch (err) {
    log('Twitter API request failed: ' + (err && err.message) + '. feed.json left unchanged.');
    return { wrote: false };
  }
  const now = o.now || new Date().toISOString();
  const feed = feedFromApi(body, handleFrom(config), now, max);
  const file = path.join(root, 'feed.json');
  let previous = null;
  try { previous = readJson(file); } catch (err) { previous = null; }
  if (previous && JSON.stringify(previous.posts) === JSON.stringify(feed.posts)) {
    log('No new posts. feed.json unchanged.');
    return { wrote: false };
  }
  fs.writeFileSync(file, JSON.stringify(feed, null, 2) + '\n');
  log('Wrote ' + feed.posts.length + ' posts to feed.json.');
  return { wrote: true, feed: feed };
}

module.exports = { main, feedFromApi, userIdFrom, handleFrom };

if (require.main === module) {
  main(process.env).catch(function (err) {
    console.log('Feed builder error: ' + (err && err.message));
  });
}
