/**
 * Simple client-side profanity filter.
 * Replaces matched words with asterisks of the same length.
 */

const BLOCKED_WORDS = [
  'fuck', 'shit', 'ass', 'bitch', 'damn', 'dick', 'pussy',
  'bastard', 'cunt', 'nigger', 'nigga', 'faggot', 'retard',
  'slut', 'whore', 'cock', 'piss', 'crap', 'asshole',
  'dumbass', 'bullshit', 'motherfucker', 'shithead', 'fuckface',
  'wanker', 'twat', 'bollocks',
];

/**
 * Check if a message contains profanity.
 * @param {string} text - The message text to check.
 * @returns {boolean} True if profanity is found.
 */
export function containsProfanity(text) {
  if (!text) return false;
  const lower = text.toLowerCase();
  return BLOCKED_WORDS.some((word) => {
    // Match whole words using word boundaries
    const regex = new RegExp(`\\b${escapeRegex(word)}\\b`, 'i');
    return regex.test(lower);
  });
}

/**
 * Censor profanity in a message by replacing with asterisks.
 * @param {string} text - The message text to filter.
 * @returns {string} The filtered message.
 */
export function censorProfanity(text) {
  if (!text) return text;
  let filtered = text;
  BLOCKED_WORDS.forEach((word) => {
    const regex = new RegExp(`\\b${escapeRegex(word)}\\b`, 'gi');
    filtered = filtered.replace(regex, '*'.repeat(word.length));
  });
  return filtered;
}

/**
 * Escape special regex characters in a string.
 */
function escapeRegex(string) {
  return string.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
}
