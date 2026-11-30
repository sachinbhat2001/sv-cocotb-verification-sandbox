module seq_det_10_mealy (
    input  wire clk,
    input  wire rst,
    input  wire din,
    output reg  det
);
    localparam [0:0] S0 = 1'b0; // Idle (no '1' prefix yet)
    localparam [0:0] S1 = 1'b1; // Seen '1'

    reg state, next_state;

    // 1. State Register (synchronous active-high reset)
    always @(posedge clk) begin
        if (rst) begin
            state <= S0;
        end else begin
            state <= next_state;
        end
    end

    // 2. Next-State & Mealy Output Logic
    always @(*) begin
        next_state = state;
        det        = 1'b0;

        case (state)
            S0: begin
                if (din) begin
                    next_state = S1;
                end else begin
                    next_state = S0;
                end
            end

            S1: begin
                if (din) begin
                    next_state = S1; // Overlapping: still ending in '1'
                    det        = 1'b0;
                end else begin
                    next_state = S0; // Saw '10'
                    det        = 1'b1;
                end
            end

            default: begin
                next_state = S0;
                det        = 1'b0;
            end
        endcase
    end
endmodule
