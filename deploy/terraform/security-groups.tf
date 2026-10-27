# Security groups for Osmiridium coordinator and party nodes.
# These are managed separately from the EKS module to allow
# fine-grained control over inter-node traffic.

resource "aws_security_group" "coordinator" {
  name_prefix = "${var.cluster_name}-coordinator-"
  vpc_id      = module.vpc.vpc_id
  description = "Security group for Osmiridium coordinator"

  tags = {
    Name = "${var.cluster_name}-coordinator"
  }

  lifecycle {
    create_before_destroy = true
  }
}

# Allow inbound REST API from anywhere (or restrict to known CIDRs)
resource "aws_security_group_rule" "coordinator_rest_ingress" {
  type              = "ingress"
  from_port         = 8080
  to_port           = 8080
  protocol          = "tcp"
  cidr_blocks       = ["0.0.0.0/0"]
  security_group_id = aws_security_group.coordinator.id
  description       = "REST API"
}

# Allow inbound gRPC from within the VPC
resource "aws_security_group_rule" "coordinator_grpc_ingress" {
  type              = "ingress"
  from_port         = 50051
  to_port           = 50051
  protocol          = "tcp"
  cidr_blocks       = [module.vpc.vpc_cidr_block]
  security_group_id = aws_security_group.coordinator.id
  description       = "gRPC (internal)"
}

# Allow all outbound
resource "aws_security_group_rule" "coordinator_egress" {
  type              = "egress"
  from_port         = 0
  to_port           = 0
  protocol          = "-1"
  cidr_blocks       = ["0.0.0.0/0"]
  security_group_id = aws_security_group.coordinator.id
  description       = "All outbound traffic"
}

resource "aws_security_group" "party" {
  name_prefix = "${var.cluster_name}-party-"
  vpc_id      = module.vpc.vpc_id
  description = "Security group for Osmiridium party nodes"

  tags = {
    Name = "${var.cluster_name}-party"
  }

  lifecycle {
    create_before_destroy = true
  }
}

# Allow party-to-party communication on MPC port
resource "aws_security_group_rule" "party_p2p_ingress" {
  type                     = "ingress"
  from_port                = 9000
  to_port                  = 9000
  protocol                 = "tcp"
  source_security_group_id = aws_security_group.party.id
  security_group_id        = aws_security_group.party.id
  description              = "Party-to-party MPC traffic"
}

# Allow coordinator to reach parties
resource "aws_security_group_rule" "party_from_coordinator" {
  type                     = "ingress"
  from_port                = 9000
  to_port                  = 9000
  protocol                 = "tcp"
  source_security_group_id = aws_security_group.coordinator.id
  security_group_id        = aws_security_group.party.id
  description              = "Coordinator to party"
}

# Allow all outbound from parties
resource "aws_security_group_rule" "party_egress" {
  type              = "egress"
  from_port         = 0
  to_port           = 0
  protocol          = "-1"
  cidr_blocks       = ["0.0.0.0/0"]
  security_group_id = aws_security_group.party.id
  description       = "All outbound traffic"
}
