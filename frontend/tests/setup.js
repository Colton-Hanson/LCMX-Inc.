// setup.js: runs once before the tests (configured in vite.config.js).
// Adds extra "matchers" like expect(element).toBeInTheDocument() / toHaveAttribute(...)
// so tests can read like plain English.
import '@testing-library/jest-dom/vitest';
// Adds expect(results).toHaveNoViolations() for the accessibility checks.
import 'vi-axe/extend-expect';
// The screens load their data through (mocked) promises. On a busy computer the default 1 second wait for something to
// show up is too short and a good test fails by timing. This only makes the tests wait longer before giving up; a test
// that really fails still fails, just a few seconds later.
import { configure } from '@testing-library/react';
configure({ asyncUtilTimeout: 5000 });
// jsdom has no canvas. The accessibility checker (vi-axe) tries to use one for its colour-contrast check and jsdom
// then prints a long "Not implemented" error each time. This quiet stand-in just says "no canvas", and the checker
// skips that one check. (Colour contrast is checked in a real browser instead.)
HTMLCanvasElement.prototype.getContext = () => null;
// jsdom has no object URLs, which the receipt picture uses.
if (!URL.createObjectURL) {
  URL.createObjectURL = () => 'blob:test-picture';
  URL.revokeObjectURL = () => {};
}
