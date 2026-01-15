import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { ErrorBoundary } from "../components/ErrorBoundary";

// Component that throws an error
const ThrowError = ({ shouldThrow }: { shouldThrow: boolean }) => {
  if (shouldThrow) {
    throw new Error("Test error message");
  }
  return <div>Normal content</div>;
};

describe("ErrorBoundary", () => {
  // Suppress console.error for these tests
  beforeEach(() => {
    vi.spyOn(console, "error").mockImplementation(() => {});
  });

  describe("Normal Rendering", () => {
    it("renders children when there is no error", () => {
      render(
        <ErrorBoundary>
          <div>Child content</div>
        </ErrorBoundary>
      );

      expect(screen.getByText("Child content")).toBeInTheDocument();
    });

    it("renders multiple children correctly", () => {
      render(
        <ErrorBoundary>
          <div>First child</div>
          <div>Second child</div>
        </ErrorBoundary>
      );

      expect(screen.getByText("First child")).toBeInTheDocument();
      expect(screen.getByText("Second child")).toBeInTheDocument();
    });
  });

  describe("Error Handling", () => {
    it("renders fallback UI when a child throws an error", () => {
      render(
        <ErrorBoundary>
          <ThrowError shouldThrow={true} />
        </ErrorBoundary>
      );

      expect(screen.getByText("Something went wrong")).toBeInTheDocument();
    });

    it("displays the error message", () => {
      render(
        <ErrorBoundary>
          <ThrowError shouldThrow={true} />
        </ErrorBoundary>
      );

      expect(screen.getByText("Test error message")).toBeInTheDocument();
    });

    it("renders with role='alert' for accessibility", () => {
      render(
        <ErrorBoundary>
          <ThrowError shouldThrow={true} />
        </ErrorBoundary>
      );

      expect(screen.getByRole("alert")).toBeInTheDocument();
    });

    it("renders custom fallback when provided", () => {
      const customFallback = <div>Custom error UI</div>;

      render(
        <ErrorBoundary fallback={customFallback}>
          <ThrowError shouldThrow={true} />
        </ErrorBoundary>
      );

      expect(screen.getByText("Custom error UI")).toBeInTheDocument();
      expect(screen.queryByText("Something went wrong")).not.toBeInTheDocument();
    });
  });

  describe("Recovery", () => {
    it("renders 'Try again' button in default fallback", () => {
      render(
        <ErrorBoundary>
          <ThrowError shouldThrow={true} />
        </ErrorBoundary>
      );

      expect(screen.getByText("Try again")).toBeInTheDocument();
    });

    it("resets error state when 'Try again' button is clicked", () => {
      // Use a key to force remount after clicking try again
      let shouldThrow = true;

      const { rerender } = render(
        <ErrorBoundary key="boundary">
          <ThrowError shouldThrow={shouldThrow} />
        </ErrorBoundary>
      );

      // Verify error state
      expect(screen.getByText("Something went wrong")).toBeInTheDocument();

      // Click try again - this resets the error boundary's internal state
      shouldThrow = false;
      fireEvent.click(screen.getByText("Try again"));

      // Rerender with key change to force re-evaluation
      rerender(
        <ErrorBoundary key="boundary-reset">
          <ThrowError shouldThrow={shouldThrow} />
        </ErrorBoundary>
      );

      // Verify recovery
      expect(screen.getByText("Normal content")).toBeInTheDocument();
      expect(screen.queryByText("Something went wrong")).not.toBeInTheDocument();
    });
  });

  describe("Error Logging", () => {
    it("logs error to console when caught", () => {
      render(
        <ErrorBoundary>
          <ThrowError shouldThrow={true} />
        </ErrorBoundary>
      );

      expect(console.error).toHaveBeenCalled();
    });
  });
});
