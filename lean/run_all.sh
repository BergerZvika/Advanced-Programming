#!/usr/bin/env bash
# Run every program of step 6 with `lean --run`, pausing between them.
cd "$(dirname "$0")"
LEAN=${LEAN:-lean}
echo "── 06d_read_input_from_the_user.lean ──"
echo "Ada" | "$LEAN" --run step6_real_programs_with_io/06d_read_input_from_the_user.lean
echo
read -r -p "Press Enter for the next program… " _ </dev/tty || true

echo "── 06e_command_line_arguments.lean ──"
"$LEAN" --run step6_real_programs_with_io/06e_command_line_arguments.lean 3 4 5
echo
read -r -p "Press Enter for the next program… " _ </dev/tty || true

