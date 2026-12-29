import assert from 'node:assert/strict';
import test from 'node:test';
import { chronology } from './kin-chronology.js';

// All dates and relationships below are synthetic test inputs.
function evaluate(facts, parents = [], partners = []) {
  return chronology({
    ids: facts.keys(),
    facts: id => facts[id],
    parents: new Map(parents),
    partners: new Map(partners),
  });
}

test('documented birth takes precedence and death remains separate', () => {
  const result = evaluate([{ born: '1801-01-02', proposedBorn: '1799', died: '3 Jun 1882' }]);
  assert.deepEqual(result.get(0), { year: 1801, died: 1882, proposed: false, generation: null });
});

test('estimates flag the whole entry without filling missing years', () => {
  const result = evaluate([{ proposedBorn: '1811' }, { born: 'ABT 1821' }, { died: '1900?' }]);
  assert.deepEqual(Array.from(result.values(), x => [x.year, x.died, x.proposed]), [
    [1811, null, true], [1821, null, true], [null, 1900, true],
  ]);
});

test('ranges, bounds and unsupported years stay off the calendar', () => {
  for (const born of ['1810-12', '1810/11', '1800\u20131810', 'BEF 1700', 'after 1200',
    '300 BCE', '0000', String(new Date().getFullYear() + 1)]) {
    assert.equal(evaluate([{ born }]).get(0).year, null, born);
  }
});

test('siblings and partners align without inferring a birth from relatives or events', () => {
  const result = evaluate([{ born: '1770' }, {}, { died: '1870' }, { event: '1820' }, {}],
    [[1, [0]], [2, [0]], [4, [4, 99]]], [[2, [3]], [3, [2]]]);
  assert.deepEqual(Array.from(result.values(), x => x.generation), [1, 0, 0, 0, null]);
  assert.deepEqual(Array.from(result.values(), x => x.year), [1770, null, null, null, null]);
});

test('a cycle shares one level between an outside parent and child', () => {
  const result = evaluate([{}, {}, {}, {}], [[1, [0, 2]], [2, [1]], [3, [2]]]);
  assert.deepEqual(Array.from(result.values(), x => x.generation), [2, 1, 1, 0]);
});

test('a shared ancestor stays above both routes to a descendant', () => {
  const result = evaluate([{}, {}, {}], [[2, [0, 1]], [1, [0]]]);
  assert.deepEqual(Array.from(result.values(), x => x.generation), [2, 1, 0]);
});

test('deep ancestry works without recursive calls', () => {
  const size = 15000;
  const parents = new Map();
  for (let id = 1; id < size; id++) parents.set(id, [id - 1]);
  const result = evaluate(new Array(size), parents);
  assert.equal(result.get(0).generation, size - 1);
  assert.equal(result.get(size - 1).generation, 0);
});
