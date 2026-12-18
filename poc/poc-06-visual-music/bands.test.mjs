import test from 'node:test';import assert from 'node:assert/strict';import {bands} from './bands.mjs';
test('normalizes frequency values',()=>assert.deepEqual(bands([0,0,255,255],2),[0,1]));
test('empty input',()=>assert.deepEqual(bands([]),[]));
test('short input',()=>assert.deepEqual(bands([255],24),[1]));
