import { render, screen } from '@testing-library/react';
import { vi, describe, it, expect, beforeEach } from 'vitest';
import App from './App';

vi.mock('./api', () => ({
  api: {
    list: vi.fn(),
    create: vi.fn(),
    update: vi.fn(),
    remove: vi.fn(),
  },
}));

import { api } from './api';

const mockApi = api as {
  list: ReturnType<typeof vi.fn>;
  create: ReturnType<typeof vi.fn>;
  update: ReturnType<typeof vi.fn>;
  remove: ReturnType<typeof vi.fn>;
};

const makeTodo = (id: number, isCompleted = false) => ({
  id,
  title: `Todo ${id}`,
  text: '',
  isCompleted,
  dateCompleted: null,
  dateAdded: '2024-01-01T00:00:00',
  priority: 'medium' as const,
  sortOrder: id,
});

beforeEach(() => {
  vi.clearAllMocks();
});

describe('items left counter', () => {
  it('shows plural label when two incomplete todos exist', async () => {
    mockApi.list.mockResolvedValue([makeTodo(1), makeTodo(2)]);
    render(<App />);
    expect(await screen.findByText('2 items left')).toBeInTheDocument();
  });

  it('shows singular label when exactly one incomplete todo exists', async () => {
    mockApi.list.mockResolvedValue([makeTodo(1)]);
    render(<App />);
    expect(await screen.findByText('1 item left')).toBeInTheDocument();
  });

  it('does not render the counter when there are no todos', async () => {
    mockApi.list.mockResolvedValue([]);
    render(<App />);
    // Wait for loading to finish by finding the empty-state text.
    await screen.findByText('Nothing to do yet.');
    expect(screen.queryByText(/items? left/)).toBeNull();
  });
});
