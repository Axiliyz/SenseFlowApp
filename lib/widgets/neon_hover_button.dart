import 'package:flutter/material.dart';

class NeonHoverButton extends StatefulWidget {
  final Widget child;
  final VoidCallback? onPressed;
  const NeonHoverButton({super.key, required this.child, this.onPressed});

  @override
  State<NeonHoverButton> createState() => _NeonHoverButtonState();
}

class _NeonHoverButtonState extends State<NeonHoverButton> {
  bool _hover = false;
  bool _pressed = false;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final base = scheme.surfaceContainerHighest;
    final hover = scheme.primary.withValues(alpha: isDark ? 0.18 : 0.12);
    final on = scheme.onSurface;

    return MouseRegion(
      onEnter: (_) => setState(() => _hover = true),
      onExit: (_) => setState(() => _hover = false),
      cursor: SystemMouseCursors.click,
      child: GestureDetector(
        onTapDown: (_) => setState(() => _pressed = true),
        onTapCancel: () => setState(() => _pressed = false),
        onTapUp: (_) => setState(() => _pressed = false),
        onTap: widget.onPressed,
        child: AnimatedContainer(
          duration: const Duration(milliseconds: 180),
          curve: Curves.easeOutCubic,
          padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
          transform: Matrix4.translationValues(
            0,
            _pressed ? 1 : (_hover ? -1 : 0),
            0,
          ),
          decoration: BoxDecoration(
            color: _hover ? hover : base,
            borderRadius: BorderRadius.circular(999),
            border: Border.all(
              color:
                  _hover
                      ? scheme.primary.withValues(alpha: 0.45)
                      : on.withValues(alpha: 0.08),
            ),
            boxShadow:
                _hover
                    ? [
                      BoxShadow(
                        color: scheme.primary.withValues(
                          alpha: isDark ? 0.18 : 0.12,
                        ),
                        blurRadius: 16,
                        offset: const Offset(0, 4),
                      ),
                    ]
                    : const [],
          ),
          child: DefaultTextStyle.merge(
            style: TextStyle(
              color: on,
              fontWeight: FontWeight.w600,
              fontSize: 13,
            ),
            child: IconTheme.merge(
              data: IconThemeData(color: on, size: 16),
              child: widget.child,
            ),
          ),
        ),
      ),
    );
  }
}
