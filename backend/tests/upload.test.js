const { describe, it } = require('node:test');
const assert = require('node:assert');

function validateHeaders(headers) {
  const requiredHeaders = ['FirstName', 'Phone', 'Notes'];
  const missingHeaders = requiredHeaders.filter(header => !headers.includes(header));
  return missingHeaders.length > 0 ? missingHeaders : null;
}

describe('Lead Upload Header Validation', () => {
  it('should return missing headers when headers are incomplete', () => {
    const headers = ['FirstName', 'Phone'];
    const result = validateHeaders(headers);
    assert.deepStrictEqual(result, ['Notes']);
  });
  
it('should return null when all required headers are present', () => {
    const headers = ['FirstName', 'Phone', 'Notes'];
    const result = validateHeaders(headers);
    assert.strictEqual(result, null);
  });
});
