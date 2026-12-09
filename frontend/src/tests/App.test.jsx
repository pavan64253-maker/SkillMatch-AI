import { fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { describe, expect, it } from 'vitest';
import { AuthProvider } from '../context/AuthContext';
import Home from '../pages/Home';
import Login from '../pages/Login';
import Register from '../pages/Register';
import ResumeUpload from '../pages/ResumeUpload';

function renderWithProviders(ui) {
  return render(
    <AuthProvider>
      <MemoryRouter>{ui}</MemoryRouter>
    </AuthProvider>
  );
}

describe('SkillMatch AI Frontend Tests', () => {
  it('renders Landing Page hero heading, CTAs, and navigation links', () => {
    renderWithProviders(<Home />);
    expect(
      screen.getByRole('heading', { name: /Find the Right Talent with Intelligent Resume Matching/i })
    ).toBeInTheDocument();
    expect(screen.getByRole('link', { name: /Analyze Resume/i })).toBeInTheDocument();
    expect(screen.getByRole('link', { name: /Explore Features/i })).toBeInTheDocument();
    expect(screen.getByText(/Make Every Resume Count/i)).toBeInTheDocument();
  });

  it('validates Login form inputs before submission', () => {
    renderWithProviders(<Login />);
    const submitBtn = screen.getByRole('button', { name: /Login/i });
    fireEvent.click(submitBtn);
    expect(screen.getByRole('alert')).toHaveTextContent(/valid email address/i);
  });

  it('validates Registration password mismatch and strength', () => {
    renderWithProviders(<Register />);
    fireEvent.change(screen.getByLabelText(/Full Name/i), { target: { value: 'Aarav Sharma' } });
    fireEvent.change(screen.getByLabelText(/Email Address/i), { target: { value: 'aarav@example.com' } });
    fireEvent.change(screen.getByLabelText(/^Password$/i), { target: { value: 'Password123' } });
    fireEvent.change(screen.getByLabelText(/Confirm Password/i), { target: { value: 'Different123' } });
    fireEvent.click(screen.getByRole('button', { name: /Create Account/i }));
    expect(screen.getByRole('alert')).toHaveTextContent(/do not match/i);
  });

  it('validates ResumeUpload requires file before analyzing', () => {
    renderWithProviders(<ResumeUpload />);
    fireEvent.click(screen.getByRole('button', { name: /Analyze Resume/i }));
    expect(screen.getByRole('alert')).toHaveTextContent(/upload a PDF or DOCX resume/i);
  });
});
